# Dependency hygiene

Read when: auditing or upgrading pub dependencies, resolving solver conflicts, choosing packages, setting up automated updates or handling an abandoned/vulnerable package.
Targets: pub (Dart 3.14), `flutter pub` commands, Dependabot/Renovate. Source: dart.dev/tools/pub/dependencies, dart.dev/tools/pub/cmd.

## Commands

| Task | Command |
|---|---|
| What is outdated | `flutter pub outdated` (columns: Current / Upgradable / Resolvable / Latest) |
| Respect constraints | `flutter pub upgrade` |
| Bump constraints too | `flutter pub upgrade --major-versions [pkg...]` |
| Add/remove | `flutter pub add pkg`, `flutter pub add dev:pkg`, `flutter pub remove pkg` |
| Why is X here | `flutter pub deps --style=compact`, `dart pub deps --json` |
| Lowest-version check (libraries) | `flutter pub downgrade && flutter test` |
| Read source | `dart pub unpack pkg` |
| Reproducible CI | commit `pubspec.lock` (apps); `flutter pub get --enforce-lockfile` (verify availability) |
| Cache repair | `flutter pub cache repair` |

## Constraint policy

| Project | Policy |
|---|---|
| App | caret constraints (`^x.y.z`), lockfile committed, upgrade on schedule |
| Library | widest compatible ranges, test lowest and highest |
| Pre-1.0 | `^0.x.y` allows only patch for x; check changelogs on every minor |
| Never | `any` in committed pubspec; `dependency_overrides` in libraries |
| Git deps | pin `ref:` to a tag/commit, comment why, replace when released |

## Upgrade routine (monthly, 1 hour)

1. `flutter pub outdated`; list majors.
2. Upgrade patch/minor: `flutter pub upgrade`; run tests.
3. Majors one group at a time (see playbook): read changelog "Breaking" sections; use migration guides; run `dart fix`.
4. Run generators; commit generated files per policy.
5. CI: analyze, tests, debug + release builds; size diff.
6. Merge small PRs; do not batch 20 majors.

## Choosing a package

| Criterion | Look for |
|---|---|
| Maintenance | release within 12 months, responsive issues, verified publisher |
| Platforms | pub.dev platform tags cover yours (android/ios/web/windows/macos/linux) |
| Quality | pub points (analysis, docs), tests, null-safe, Dart 3 |
| Size/deps | few transitive deps; native deps (check minSdk, iOS deployment target, privacy manifest, 16 KB page size) |
| License | MIT/BSD/Apache; check copyleft for distribution |
| Security | advisories (osv.dev), permissions it adds to manifest/plist |
| Lock-in | wrap behind your interface so replacement costs little |
Prefer first-party (`flutter.dev`, `dart.dev`, `firebase.google.com`) and well-known publishers. Fewer plugins = fewer native build failures.

## Automation

Dependabot:
```yaml
version: 2
updates:
  - package-ecosystem: pub
    directory: /
    schedule: { interval: weekly }
    groups: { minor-and-patch: { update-types: [minor, patch] } }
  - package-ecosystem: gradle
    directory: /android
    schedule: { interval: weekly }
  - package-ecosystem: github-actions
    directory: /
    schedule: { interval: weekly }
```
Renovate alternative (supports pub, grouping, schedules, lockfile maintenance: verify `pub` manager status). Require CI to pass; auto-merge only patch updates of low-risk packages.
Security: `osv-scanner --lockfile=pubspec.lock` (verify support) and GitHub Dependabot alerts; subscribe to advisories of native SDKs you embed (Firebase, Stripe, Mapbox).

## Solver conflicts

1. Read the message bottom-up: which two packages disagree on which dependency.
2. `flutter pub deps` to see the tree; `flutter pub outdated` to see whether a newer version of one side relaxes the constraint.
3. Upgrade the older package; if abandoned, find an alternative or temporarily depend on a git fork with the fix.
4. As last resort `dependency_overrides` in the app only, with a comment: `# TODO(owner): remove when pkg X ≥ 3.2 (issue #123), by 2027-03-01`.
5. Do not widen `sdk:` constraints to silence errors.

## Abandoned or vulnerable package

| Option | When |
|---|---|
| Update | fixed version exists |
| Replace | adapter interface exists; alternative maintained |
| Fork | small fix, publish to private registry or git ref, upstream PR |
| Inline | tiny code: copy (license permitting) into your repo |
| Remove | feature not worth risk |
Record decision in `docs/dependencies.md` (package, why, owner, review date).

## Native dependency drift

Plugins pull Gradle/Pod/SwiftPM dependencies that move min SDKs and policies: after every plugin upgrade check `minSdk`, iOS deployment target, new permissions in merged manifest, new privacy manifest entries, size diff, and Data safety/App Privacy impacts.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| "Resolvable" differs from "Latest" | an incompatible peer | upgrade peer first |
| Lockfile churn in PRs | developers on different SDKs | pin SDK, regenerate on one version |
| CI picks different versions than local | lockfile ignored/untracked | commit it, enforce |
| Plugin upgrade breaks iOS only | Pod/SwiftPM deployment target | align targets, clean Pods |
| Tests pass, release crashes | R8/obfuscation vs new SDK | run release smoke tests |

## Checklist

- [ ] Lockfile committed; overrides documented with expiry
- [ ] Monthly update routine and automated PRs configured
- [ ] New packages checked for maintenance, platforms, size, privacy impact
- [ ] Abandoned/vulnerable packages have an owner and a plan
