# Shared packages, pub workspaces, versioning and publishing

Read when: splitting code into packages, sharing models between app and server, setting up a monorepo, bumping versions, or publishing to pub.dev or a private registry.
Targets: Dart 3.14 pub (workspaces since Dart 3.6), pub.dev publishing, `melos` (verify current major and whether workspace-native). Sources: dart.dev/tools/pub/workspaces, dart.dev/tools/pub/publishing, dart.dev/tools/pub/automated-publishing.

## Monorepo layout

```
repo/
  pubspec.yaml            # root: workspace members
  packages/
    domain/               # pure Dart: models, validation, Result
    api_client/           # generated/handwritten client (pure Dart)
    design_system/        # Flutter package
  apps/
    mobile/               # Flutter app
  services/
    api/                  # shelf/Serverpod server
```
Root `pubspec.yaml`:
```yaml
name: repo_workspace
publish_to: none
environment: { sdk: ^3.14.0 }
workspace:
  - packages/domain
  - packages/api_client
  - packages/design_system
  - apps/mobile
  - services/api
```
Members: `resolution: workspace` in each `pubspec.yaml`, depend on siblings by name (`domain: any` is resolved to the workspace path, verify syntax in docs: members list the dependency by name and version constraint, no `path:` needed). One shared `pubspec.lock` at the root and a single resolved version set: conflicts surface early. Run `dart pub get` (or `flutter pub get`) at the root.

Melos/`dart run` scripts: run tasks across members (`melos exec -- flutter test`, `melos run analyze`), version bumps with conventional commits, changelog generation. Use only what workspaces don't give (scripts, versioning).

## What belongs where

| Package | Depends on | Rules |
|---|---|---|
| domain | nothing but `meta`/`collection` | no IO, no Flutter, no JSON library coupling if avoidable |
| api_client | domain, `http`/`dio` | pure Dart; usable by app, CLI, server tests |
| design_system | Flutter | no feature imports |
| app | all | composition root |
| server | domain | never imports Flutter packages |
Dependency direction is enforced with lints (`import_lint`/`dependency_validator`, verify) and CI check: `dart pub deps -s list` for forbidden packages (e.g. grep `flutter` in server).

## Versioning and constraints

| Rule | Detail |
|---|---|
| Semver | breaking → major (for `0.x`, minor is breaking) |
| Constraints | libs: wide caret ranges (`^2.1.0`), apps: lockfile pins |
| SDK | libs support the oldest SDK that compiles; apps `sdk: ^3.14.0` |
| `dependency_overrides` | only in the workspace root for local dev; never in published packages |
| Deprecation | `@Deprecated('Use x. Removal in 3.0.0')` at least one minor before removal |
| Changelog | `CHANGELOG.md` with every version (pub.dev shows it) |

## Public API hygiene

`lib/foo.dart` exports the public API; implementation in `lib/src/`; hide with `export 'src/a.dart' show A;`. Document all public members (`public_member_api_docs`). `@internal`/`@visibleForTesting` (`package:meta`). Examples in `example/`. `dart doc .` renders locally; `dart pub publish --dry-run` runs validation; `pana` approximates the pub.dev score.

## Publishing

```bash
dart pub publish --dry-run     # check license, size (<100 MB), required fields
dart pub publish               # human login; do not run unattended
```
Required: `pubspec.yaml` `name`, `version`, `description` (60-180 chars), `repository`, OSI `LICENSE`, `README.md`. Optional: `topics` (≤5), `funding`, `screenshots`, `issue_tracker`, `platforms`. Retraction: `dart pub retract` within 7 days; `discontinued` flag for abandoned packages; verified publisher recommended.
Automated publishing (GitHub Actions): enable on pub.dev package admin page, restrict by repository and tag pattern (e.g. `v{{version}}`), workflow with `permissions: { id-token: write }` then `dart pub publish --force` (verify). No long-lived tokens in secrets.

## Private distribution

| Option | Use |
|---|---|
| `git:` dependency with `ref:` tag/commit (+ `path:` for monorepo subfolder) | simplest; pin to a tag; needs deploy key in CI |
| Private hosted registry (`unpub`, Cloudsmith, Artifactory, GitHub Packages not supported natively: verify) | `hosted: { name: x, url: https://pub.company.com }`; `dart pub token add <url>` |
| `publish_to: none` + workspace | internal-only code |
Never commit registry tokens; CI uses `DART_PUB_TOKEN`-style secrets via `dart pub token add --env-var` (verify).

## Dependency hygiene

`dart pub outdated`, `dart pub upgrade --major-versions`, `dart pub deps --style=compact`, `dart pub downgrade` in CI for libraries (tests pass at lowest allowed versions), `osv-scanner`/Dependabot (`package-ecosystem: pub`) for advisories, remove unused (`dependency_validator`). Prefer fewer, well-maintained dependencies (publisher verified, recent release, null-safe, platform tags).

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `Because x depends on y from path...` conflicts | mixing path deps and workspace | use workspace resolution only |
| Flutter leaks into server image | domain imports Flutter | enforce direction; separate pubspecs |
| Publish rejected: "dependency from path" | path/git deps in published package | switch to hosted constraints |
| Consumers break on minor release | public API changed | semver discipline, API diff (`dart pub global run dart_apitool`, verify) |
| Slow `pub get` in CI | no cache | cache `~/.pub-cache` and `.dart_tool` where safe |
| Generated files differ per member | different generator versions | single workspace lock |

## Checklist

- [ ] Layering rules documented and checked in CI
- [ ] Workspace root lock committed; no stray overrides
- [ ] Library public API documented, changelog updated, dry-run clean
- [ ] Automated or human-approved publishing, no stored tokens
