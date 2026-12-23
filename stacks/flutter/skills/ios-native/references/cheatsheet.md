# iOS Cheatsheet

## Commands

```
xcodebuild -version
xcode-select -p
xcrun simctl list devices available
xcodebuild -scheme Runner -configuration Release -destination 'generic/platform=iOS' archive -archivePath build/App.xcarchive
xcodebuild -exportArchive -archivePath build/App.xcarchive -exportOptionsPlist ExportOptions.plist -exportPath build/ipa
flutter build ipa --release
pod install --repo-update            # if CocoaPods still used
```

## Scene lifecycle (required with iOS 27 SDK)

Info.plist:
```xml
<key>UIApplicationSceneManifest</key>
<dict>
  <key>UIApplicationSupportsMultipleScenes</key><false/>
  <key>UISceneConfigurations</key>
  <dict>
    <key>UIWindowSceneSessionRoleApplication</key>
    <array><dict>
      <key>UISceneConfigurationName</key><string>Default Configuration</string>
      <key>UISceneDelegateClassName</key><string>$(PRODUCT_MODULE_NAME).SceneDelegate</string>
    </dict></array>
  </dict>
</dict>
```
SwiftUI `App` lifecycle already uses scenes. For Flutter, follow the UIScene migration guide on docs.flutter.dev.

## SwiftUI skeleton (Observation)

```swift
@MainActor @Observable
final class ProfileModel {
    var state: LoadState<Profile> = .loading
    private let repo: ProfileRepository
    init(repo: ProfileRepository) { self.repo = repo }
    func load() async { state = await .init { try await repo.fetch() } }
}

struct ProfileView: View {
    @State private var model: ProfileModel
    init(repo: ProfileRepository) { _model = State(initialValue: ProfileModel(repo: repo)) }
    var body: some View {
        content.task { await model.load() }
    }
}
```
(`LoadState` is a project-defined enum: loading/loaded/failed.)

## Info.plist usage strings (add only what you use)

`NSCameraUsageDescription`, `NSPhotoLibraryUsageDescription`, `NSLocationWhenInUseUsageDescription`, `NSMicrophoneUsageDescription`, `NSFaceIDUsageDescription`, `NSUserTrackingUsageDescription` (only with ATT).

## App Store Connect checklist

Build uploaded (Xcode 26+/iOS 26 SDK now), privacy nutrition labels, privacy manifest, age rating questionnaire, screenshots per device class, reviewer notes + demo account, in-app account deletion if sign-up exists, export compliance.
