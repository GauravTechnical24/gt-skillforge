---
name: react-native-core
description: Use for React Native apps (New Architecture, Hermes, Metro): components, navigation, state, styling, platform code, debugging, upgrades.
---

# React Native

- **Architecture:** New Architecture only (Fabric + TurboModules) since 0.82; Hermes V1 default since 0.84. Legacy-architecture libraries must be replaced or updated.
- **Language:** TypeScript strict; ESLint flat config (RN 0.84+); function components + hooks (React 19.2 baseline, see `references/versions.md`).
- **Structure:** feature folders (`features/<name>/{components,hooks,api,types}`), thin screens, shared UI in `components/ui`; no business logic inside JSX.
- **Navigation:** Expo Router (file-based) or React Navigation; typed routes; deep links validated, never trusted.
- **State:** server state in TanStack Query (cache, retries, invalidation); local UI state in `useState`/`useReducer`; app-wide client state in a small store (Zustand/Redux Toolkit if the project has it). Persist with MMKV/AsyncStorage; secrets only in Keychain/Keystore (`expo-secure-store`).
- **Styling:** `StyleSheet.create` or the project's system; dimensions from `useWindowDimensions` (foldables, tablets, rotation), never `Dimensions.get` at module load; safe areas via `react-native-safe-area-context`; edge-to-edge on Android.
- **Platform code:** `Platform.select`/`.ios.tsx`/`.android.tsx`; feature-detect, do not sniff OS versions.
- **Accessibility:** `accessibilityLabel`/`role`, 44-48 touch targets, Dynamic Type/font scale, screen-reader order.
- **Debug:** React Native DevTools, Hermes profiler, `npx react-native doctor`/`npx expo-doctor`; clear Metro cache (`--reset-cache`) only after confirming the error.
- **Upgrade:** use the React Native Upgrade Helper; upgrade one minor at a time; run `npx expo install --fix` in Expo projects.
- Public env vars (`EXPO_PUBLIC_*`) are embedded in the bundle: never put secrets there.

Related: `expo`, `rn-performance`, `rn-native-modules`; generic `dev-security`, `dev-test-gate`.
