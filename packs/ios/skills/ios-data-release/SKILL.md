---
name: ios-data-release
description: Use for iOS persistence, privacy and App Store release: SwiftData/Core Data, Keychain, privacy manifest, permissions, signing, TestFlight.
---

# iOS data, privacy, release

- **Storage:** SwiftData (or Core Data if the project uses it) for model data with versioned migrations; `UserDefaults` for small non-sensitive settings; **Keychain** for tokens/secrets; files in the app container with proper data-protection class.
- **Network:** `URLSession` async APIs; ATS stays on (no blanket exceptions); typed errors; retry only idempotent calls.
- **Privacy:** `PrivacyInfo.xcprivacy` for the app and third-party SDKs (required-reason APIs, data collection); a usage string in Info.plist for every permission (missing string = crash); ask in context.
- **Account rules:** in-app account deletion if accounts exist; Sign in with Apple when offering third-party social login.
- **Build/sign:** automatic signing locally; CI uses App Store Connect API key; pin Xcode version; bump build number each upload; archive → TestFlight → phased release.
- **Pre-submission:** built with the SDK Apple currently requires (see `swiftui/references/versions.md`), UIScene lifecycle adopted, dSYMs uploaded, screenshots and review notes ready, no private API.

Never upload, submit or tag without explicit user approval; prepare and ask.
