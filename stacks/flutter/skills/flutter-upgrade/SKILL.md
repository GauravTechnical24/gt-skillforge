---
name: flutter-upgrade
description: Use to upgrade Flutter/Dart SDK versions, dependencies and Android/iOS toolchains safely: breaking-change triage, deprecation fixes, rollback plan, dependency hygiene.
---

# Flutter and Dart upgrades

Upgrades are projects: branch, small steps, CI green between, rollback ready. The 3.50-specific migration (material_ui, AGP 9, SwiftPM, UIScene) is in the flutter-dart skill's 3.50 migration reference; this skill is the general method.

## Quick rules

- Pin the SDK per project (`.fvmrc` with FVM, or `flutter-version-file` in CI). Upgrade deliberately, not by `flutter upgrade` on a dev laptop mid-sprint.
- Read the release notes and the breaking-changes index for every version between current and target (docs.flutter.dev/release/breaking-changes, dart.dev/resources/breaking-changes) before touching code.
- Upgrade order: SDK → `dart fix --apply` → dependencies (in groups) → Android toolchain → iOS/macOS toolchain → web/desktop → CI images → store/policy items.
- Never jump over many releases blindly: step one stable at a time when the jump is >2 releases or touches platform toolchains; at least run `flutter analyze` at each step.
- `dart fix --dry-run` first, review the diff, then `--apply`; commit mechanical changes separately from manual fixes.
- Dependencies: `flutter pub outdated`; upgrade groups (state, networking, codegen, Firebase, UI kits) one at a time; generators together (build_runner, freezed, json_serializable, riverpod_generator).
- No new `dependency_overrides`; if unavoidable, add an owner, a link to the upstream issue and a removal date.
- Goldens will move: regenerate on the CI OS and review every diff; do not mass-accept.
- Verify on devices: clean install and upgrade-from-previous-release on both stores' builds; release mode, obfuscated.
- Track toolchain minimums in `docs/toolchain.md` (Flutter, Dart, AGP, Gradle, KGP, JDK, Xcode, iOS/Android min versions) and in CI; update when upgrading.
- Keep a rollback: the previous release tag and SDK pin builds identically; do not delete `pubspec.lock` history.
- Time-box platform upgrades (AGP/Xcode) separately: they block store submission via policy deadlines (see the release skill's store requirements).

## Decision table

| Situation | Approach |
|---|---|
| Patch/stable bump within the same quarter | upgrade SDK, run analyze/tests, ship normally |
| Several stables behind | step through each, one PR per step |
| Dependency blocks the SDK | upgrade/replace it first on the old SDK if possible; else fork/patch temporarily |
| Package abandoned | replace via adapter interface (see refactoring playbook in the review skill) |
| Plugin incompatible with new AGP/Xcode | check issues/PRs, pin plugin to git commit with fix, report upstream |
| Policy deadline (targetSdk, Xcode SDK) | schedule as a dated epic with test matrix |

## References

| File | Read when |
|---|---|
| `references/upgrade-playbook.md` | step-by-step upgrade procedure, FVM/CI pinning, verification matrix, rollback |
| `references/breaking-changes-history.md` | recognising and fixing known breaking changes across recent Flutter/Dart versions |
| `references/dependency-hygiene.md` | pub outdated workflow, constraints, overrides, audits, Dependabot/Renovate, abandoned packages |
