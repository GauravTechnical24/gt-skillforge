# Official References and Verification Register

**Checked:** 7 December 2026  
**Important:** Web pages and platform policies change. Re-open the relevant source before starting a new project or release.

## Flutter architecture

- Guide to app architecture: https://docs.flutter.dev/app-architecture/guide
- Architecture recommendations: https://docs.flutter.dev/app-architecture/recommendations
- Common architecture concepts: https://docs.flutter.dev/app-architecture/concepts
- Architecture case study (Compass): https://docs.flutter.dev/app-architecture/case-study
- UI layer case study: https://docs.flutter.dev/app-architecture/case-study/ui-layer
- Data layer case study: https://docs.flutter.dev/app-architecture/case-study/data-layer
- Optimistic state: https://docs.flutter.dev/app-architecture/design-patterns/optimistic-state
- Offline-first: https://docs.flutter.dev/app-architecture/design-patterns/offline-first
- Command pattern: https://docs.flutter.dev/app-architecture/design-patterns/command
- Result pattern: https://docs.flutter.dev/app-architecture/design-patterns/result
- Key-value data: https://docs.flutter.dev/app-architecture/design-patterns/key-value-data
- SQL persistence: https://docs.flutter.dev/app-architecture/design-patterns/sql

## Flutter platform, data and testing

- Testing overview: https://docs.flutter.dev/testing/overview
- Integration testing: https://docs.flutter.dev/cookbook/testing/integration/introduction
- Testing and debugging: https://docs.flutter.dev/testing
- Data and backend: https://docs.flutter.dev/data-and-backend
- Persistence: https://docs.flutter.dev/data-and-backend/persistence
- Networking: https://docs.flutter.dev/data-and-backend/networking
- Serialization: https://docs.flutter.dev/data-and-backend/serialization
- Flutter security overview: https://docs.flutter.dev/security
- Flutter architectural overview: https://docs.flutter.dev/resources/architectural-overview

## Dart

- Dart package layout: https://dart.dev/tools/pub/package-layout
- Dart analyzer: https://dart.dev/tools/analysis
- Effective Dart: https://dart.dev/effective-dart
- Dart language: https://dart.dev/language

## Android and Apple platform references

- Android security best practices: https://developer.android.com/privacy-and-security/security-best-practices
- Android app security: https://developer.android.com/privacy-and-security
- Android network security configuration: https://developer.android.com/privacy-and-security/security-config
- Android permissions: https://developer.android.com/guide/topics/permissions/overview
- Apple Platform Security: https://support.apple.com/guide/security/welcome/web
- Apple Keychain Services: https://developer.apple.com/documentation/security/keychain_services
- App Transport Security: https://developer.apple.com/documentation/bundleresources/information_property_list/nsapptransportsecurity
- App privacy details: https://developer.apple.com/app-store/app-privacy-details/

## How to maintain this register

For each new project:
1. Record exact Flutter and Dart versions.
2. Verify SDK/platform compatibility.
3. Verify the current API page for every package used.
4. Verify Android target SDK and Apple deployment/privacy requirements.
5. Add project-specific backend/API and store policy sources.
6. Update this register when a referenced page moves or a recommendation changes.

## Evidence and limitations

This playbook was checked against the official Flutter architecture guide/recommendations, Compass case study, architecture concepts, optimistic state, offline-first, testing overview, Flutter security overview, and Dart package-layout guidance. It is an engineering synthesis, not a claim that every example is a complete runnable application.
