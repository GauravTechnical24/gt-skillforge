# iOS integration for Flutter apps (ios/ folder)

Read when: editing `ios/` in a Flutter project: scenes, Info.plist, entitlements, universal links, push, extensions, SwiftPM vs CocoaPods, add-to-app, or iOS-only bugs.
Targets: Flutter 3.50, Xcode 27 SDK support, iOS 15 minimum, UIScene lifecycle, Swift 6. Sources: docs.flutter.dev/platform-integration/ios (verify details, especially scene delegate wiring).

## Project files

| File | Purpose |
|---|---|
| `ios/Runner.xcworkspace` | open this (not `.xcodeproj`) when Pods are used |
| `ios/Runner/Info.plist` | usage strings, URL schemes, scene manifest, ATS |
| `ios/Runner/AppDelegate.swift`, `SceneDelegate.swift` | lifecycle: follow Flutter's current UIScene migration guide |
| `ios/Runner/Runner.entitlements` | push, associated domains, app groups, keychain sharing |
| `ios/Runner/PrivacyInfo.xcprivacy` | app privacy manifest (plugins ship their own) |
| `ios/Podfile` (+lock) | CocoaPods plugins: `platform :ios, '15.0'` |
| `ios/Flutter/*.xcconfig` | build settings per config; flavors |
| `ios/Runner.xcodeproj` | targets, schemes, signing |
Do not edit `GeneratedPluginRegistrant.*`. Swift Package Manager is the default integration for plugins that support it; CocoaPods remains for the rest (check the `flutter build ios` warnings).

## Info.plist essentials

| Key | Note |
|---|---|
| `NS*UsageDescription` | one specific, truthful string per used permission (camera, photos, location when-in-use, microphone, Face ID, contacts, local network, Bluetooth) |
| `ITSAppUsesNonExemptEncryption` | `false` if only standard HTTPS |
| `CFBundleURLTypes` / `LSApplicationQueriesSchemes` | custom schemes, `canLaunchUrl` allowlist |
| `UIApplicationSceneManifest` | required for UIScene lifecycle |
| `UIBackgroundModes` | only needed ones: `remote-notification`, `fetch`, `processing`, `location` |
| `NSAppTransportSecurity` | no `NSAllowsArbitraryLoads`; narrow exceptions for dev hosts only |
| `UIStatusBarStyle`, `UISupportedInterfaceOrientations~ipad` | include all orientations for iPad multitasking |

## Universal links and push

1. Associated Domains capability `applinks:app.example.com`; host `/.well-known/apple-app-site-association` (JSON, no redirect, `application/json`) with `appIDs` `TEAMID.bundleid` and path components.
2. Test: `xcrun simctl openurl booted https://app.example.com/share/1`; on device use Notes link or `swcutil` logs.
3. Push: Push Notifications capability, APNs key (.p8) uploaded to Firebase/your provider; `UIBackgroundModes` `remote-notification` for silent pushes; request permission in context via plugin; test on a real device (simulators support APNs payload drag-drop since Xcode 11.4 but token flows differ).

## Extensions, widgets, App Groups

Home-screen widgets/Share/notification service extensions are native targets in `ios/`: add a target in Xcode, App Group `group.com.example.app` shared with Runner entitlements, share data via `UserDefaults(suiteName:)` (plugin `home_widget`, verify) or shared files. Extension targets need their own signing profiles (fastlane match lists all identifiers), deployment target matched, and privacy manifests. Keep extension memory small (hard limits).

## Swift 6 and plugins

Strict concurrency: `@MainActor` for UI/Flutter plugin entry points (`FlutterPlugin.handle` runs on main), `Sendable` payloads across actors, avoid `Task.detached` capturing non-Sendable state. Plugin warnings you cannot fix: do not silence globally; pin plugin or set the plugin target to Swift 5 language mode via `post_install` (CocoaPods) as a documented stopgap.

## Add-to-app

`flutter create -t module`; embed via CocoaPods (`flutter_module/.ios/Flutter/podhelper.rb`) or frameworks (`flutter build ios-framework`). Pre-warm `FlutterEngine(name:)` in app startup, `engine.run()`, present `FlutterViewController(engine:...)`. Use `FlutterEngineGroup` for several screens. Navigation back to native via Pigeon calls.

## Debug and tooling

| Task | Command |
|---|---|
| List simulators/devices | `xcrun simctl list devices`, `flutter devices` |
| Clean Pods | `cd ios && pod deintegrate && pod install --repo-update` |
| Rebuild with logs | `flutter build ios --debug --no-codesign -v` |
| Open crash logs | Xcode → Window → Devices and Simulators → View Device Logs |
| Instruments | Product → Profile (Time Profiler, Allocations, Hangs) |
| Verify archive | `xcodebuild -exportArchive`, `codesign -dvv`, `security cms -D -i embedded.mobileprovision` |
| Symbols | dSYMs inside xcarchive |

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| App crashes on permission use | missing usage string | add key |
| Universal links open Safari | AASA invalid/redirect/cached | validate JSON, reinstall, Apple CDN cache delay |
| Push token null | missing capability/profile, simulator | enable capability, real device |
| Pod install fails on Apple Silicon | arch/ruby gem issues | use system/rbenv Ruby, `arch -arm64 pod install` |
| Archive fails: extension signing | extension bundle id/profile missing | add to match/ASC |
| Layout breaks in iPad split view | locked orientation / fixed size | support all orientations, size classes |
| Black screen after Xcode upgrade | scene lifecycle migration incomplete | follow guide |

## Checklist

- [ ] UIScene manifest + delegates per Flutter's current guide
- [ ] Usage strings and privacy manifest complete
- [ ] Associated domains and AASA validated; push tested on device
- [ ] Extensions share App Group and signing identifiers
