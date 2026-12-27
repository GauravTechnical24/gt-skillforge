---
name: mobile-discover
description: Use first on an existing or unfamiliar mobile repo: inspect structure, versions and risks, then produce a map and plan. Read-only, no code edits.
---

# Discover (read-only)

Establish facts before changing anything. Distinguish verified facts from assumptions.

## Steps (cheap first)

1. `git status` (preserve uncommitted work). Read README, AGENTS.md, `pubspec.yaml`/`build.gradle(.kts)`/`Package.swift`, lockfile, `analysis_options.yaml`, CI config.
2. Record versions: `flutter --version`, `dart --version`, `flutter doctor -v`, JDK, AGP/Gradle/Kotlin, Xcode. Compare with `flutter-dart/references/versions.md`, `android-native/references/versions.md`, `ios-native/references/versions.md`.
3. Outline folders two levels deep. Find entry points, routing, DI/state, network, storage, auth, test conventions.
4. Map requirements to data entities, user flows, sensitivity, and online/offline behavior.
5. Run if possible: `flutter analyze`, `flutter test`, `flutter pub outdated`, debug build. Note failures, test/lib ratio, files over 500 lines.
6. Risk scan: secrets, cleartext, insecure storage, exported components; platform deadlines (Play target API, iOS SDK/UIScene, AGP 9, bundled Material/Cupertino); abandoned or unpinned packages; orientation locks and fixed widths.

## Rules

- Do not edit code. Do not ask for information already in files.
- Check current official docs for anything version-sensitive.

## Output (keep under ~60 lines)

```
Stack & versions:
Architecture & key modules (path → role):
Run / test / release commands:
Findings (severity-ranked, path:line):
Upgrade path (ordered, with risk):
Open questions:
```

## References

| File | Read when |
|---|---|
| `references/audit-commands.md` | exact read-only commands and greps for versions, structure, risks, health |
| `references/risk-catalog-and-plan.md` | severity scale, risk catalog, upgrade path and feature plan templates |
