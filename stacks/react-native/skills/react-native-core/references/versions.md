# React Native / Expo versions (checked 2026-12-22)

- React Native 0.88 released 2026-10-19 (W3C EventTarget event dispatch, variable fonts, SceneDelegate support, SwiftPM still experimental, bundles React 19.3.0, no breaking changes claimed). 0.89 was scheduled for 2026-12-07: verify at reactnative.dev/docs/releases. RN supports the latest 3 minors.
- New Architecture only since 0.82; Hermes V1 default since 0.84; 0.81/Expo SDK 54 were the last with Legacy Architecture support.
- Expo SDK 58 (RN 0.88, built for iOS 27, `expo-hinge` for foldables). SDK 57 = RN 0.86 (June 30, 2026). SDK 56 = RN 0.85 + React 19.2 (May 21, 2026; known Hermes V1 memory regression fixed in 57). Expo is exploring a new cadence with smaller non-breaking SDKs.
- Node: RN 0.81 required Node ≥20.19.4; use current LTS (Node 26) or 24.
- Sources: reactnative.dev/blog, reactnative.dev/docs/releases, expo.dev/changelog.
