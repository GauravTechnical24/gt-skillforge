---
name: rn-native-modules
description: Use to add native code to React Native: Expo Modules API, TurboModules/Fabric components, config plugins, permissions, platform views, New Architecture compat.
---

# Native modules

Prefer, in order: maintained library (check last release, New Architecture support, Expo compatibility) → **Expo Modules API** (Swift/Kotlin, `create-expo-module`) → TurboModule/Fabric component (codegen from typed spec) → bare native code.

1. Define the JS/TS API first (typed, minimal, promise-based; events via emitters).
2. Implement Kotlin and Swift; keep the main thread free; map native errors to typed codes.
3. Declare permissions/entitlements: Android manifest, iOS Info.plist usage strings; wrap in a config plugin so prebuild reproduces them.
4. Lifecycle: remove listeners on teardown; handle app background/foreground; survive Activity recreation.
5. Test: JS unit tests with a mock; native unit tests; real-device manual test; denied-permission and unsupported-OS paths.
6. Build both platforms from a clean prebuild and report what was not run.

Rules: no secrets in module logs; legacy-bridge-only APIs are not acceptable on RN ≥0.82; do not hand-edit generated codegen output.
