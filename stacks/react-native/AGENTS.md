# AGENTS.md (React Native and Expo)
Stack: React Native 0.88 (New Architecture) · Expo SDK 58 · Expo Router · TypeScript strict
Commands: `npx expo install <pkg>` · `npx tsc --noEmit` · `npx expo lint` · `npx expo-doctor` · `npx jest`
Rules: use `expo install` for native-aware packages; no secrets in `EXPO_PUBLIC_*`; FlatList/FlashList for long lists with stable keys; test on a real device or dev build for native modules.
Skills to use: react-native-core, expo, rn-performance, rn-native-modules, rn-testing-release.
