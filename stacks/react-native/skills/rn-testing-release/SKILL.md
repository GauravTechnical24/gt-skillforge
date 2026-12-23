---
name: rn-testing-release
description: Use when testing and shipping React Native/Expo apps: Jest and React Native Testing Library, Maestro/Detox E2E, EAS Build/Submit/Update, versions, signing, OTA rules and store checks.
---
# React Native testing and release

## Tests
- **Unit/component**: Jest (`jest-expo` preset in Expo projects) + React Native Testing Library (`render`, `screen.getByRole/getByText`, `userEvent`, `waitFor`/`findBy*`). Query by role/text like a user; avoid testing implementation details or snapshot-everything.
- Mock native modules at the boundary (`jest.mock`) and use fake timers deliberately; test hooks with `renderHook`; use MSW or a fake API client for network.
- **Types and lint** are tests: `npx tsc --noEmit`, `npx expo lint`, `npx expo-doctor` (dependency/config mismatches) in CI.
- **E2E**: Maestro (YAML flows, simplest) or Detox for critical journeys on dev builds; run on CI devices/simulators; keep flows few and deterministic (seed accounts, test backend).
- Test on a real device for camera, push, biometrics, deep links, background behavior; Expo Go is not enough for custom native code (use a development build).

## Builds and release (EAS)
- `eas build --profile development|preview|production`; profiles in `eas.json` (internal distribution for QA, store for production). Env vars/secrets via EAS environment variables, not committed; `EXPO_PUBLIC_*` values are public.
- App versioning: `version` (user-facing) and build numbers (`ios.buildNumber`, `android.versionCode`; use `"appVersionSource": "remote"` with auto-increment to avoid clashes).
- Signing: let EAS manage credentials or document your own; never commit keystores/certs.
- `eas submit` to App Store Connect / Play; first submission of a new app is manual in the consoles. Ask before submitting.
- Store requirements change: check current targetSdk (Android) and Xcode/SDK (iOS) minimums before release.

## OTA updates (EAS Update / expo-updates)
- Ship JS/asset changes only; **native changes (new native module, SDK/RN upgrade, permissions, config plugin changes) need a new binary**. Use `runtimeVersion` policy (`appVersion` or `fingerprint`) so updates only reach compatible binaries.
- Channels per environment, staged rollouts, and a rollback plan; never push an update that depends on a native change not yet in users' binaries.
- App store rules: OTA must not change the app's primary purpose.

## Pre-release checklist
`tsc`, lint, unit tests, `expo-doctor` clean · release build smoke-tested (not just dev) · New Architecture compatibility of every native dependency checked · permissions strings present (iOS `Info.plist` usage descriptions, Android permissions) · privacy/data-safety forms match SDKs · crash reporting (Sentry) and source maps uploaded · deep links and push tested on device.

## Upgrades
Follow the Expo SDK upgrade guide in order (SDK by SDK), run `npx expo install --fix`, rebuild native projects (prebuild is reproducible; avoid hand-editing `ios/`/`android/` unless you own them), re-run E2E.
