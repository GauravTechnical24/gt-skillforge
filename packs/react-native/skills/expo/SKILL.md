---
name: expo
description: Use for Expo projects: SDK upgrades, Expo Router, config plugins, prebuild, EAS Build/Submit/Update, dev builds, Expo UI and modules.
---

# Expo

- Create: `npx create-expo-app@latest`; check the template's SDK. Current SDK 58 (RN 0.88, iOS 27): see `react-native-core/references/versions.md`.
- Install libraries with `npx expo install <pkg>` (pins SDK-compatible versions); fix drift with `npx expo install --fix`; diagnose with `npx expo-doctor`.
- Config lives in `app.json`/`app.config.ts`; native changes through **config plugins**, not hand-edited `ios/`/`android/` (prebuild regenerates them; prebuild clears native dirs in SDK 57+).
- Routing: Expo Router (`app/` directory, typed routes). Use `Stack`/`Tabs` layouts; guard auth in a layout with redirects.
- Builds: development build (`expo-dev-client`) for native modules; Expo Go only for simple SDK-only apps. EAS: `eas build`, `eas submit`, `eas update` (OTA JS/asset updates only, never native code changes; respect runtime versions and store policy).
- Secrets: EAS secrets for build-time; `EXPO_PUBLIC_*` is public. Never commit keystores or provisioning profiles.
- Expo UI (`@expo/ui`): stable SwiftUI/Jetpack Compose components as of SDK 56; use when truly native controls are needed.
- Upgrade: read the SDK changelog, upgrade one SDK at a time, run doctor, build dev clients for both platforms, then test.
- Releases: `eas build --profile production`, internal testing → TestFlight/Play internal → staged rollout. Ask before submitting.
