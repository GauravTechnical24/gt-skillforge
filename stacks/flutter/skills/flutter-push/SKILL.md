---
name: flutter-push
description: Use for Flutter push notifications: Firebase Cloud Messaging and APNs setup, permissions, token registration, foreground/background/terminated handling, local notifications, channels, and notification deep links.
---

# Flutter Push Notifications (FCM + local)

Targets: `firebase_core`, `firebase_messaging`, `flutter_local_notifications` (its API changed in recent majors: verify), FlutterFire CLI, Android 17 / targetSdk 36+, iOS 27. Confirm versions with `flutter pub add`.

## Quick rules

- Push is a signal, not data: payload carries ids and a route; the app fetches the content and reconciles state from the backend.
- Ask for notification permission in context (after value is shown), not at first launch. Android 13+ needs runtime `POST_NOTIFICATIONS`; iOS prompts via `requestPermission`. Handle denied/provisional states and offer a settings deep link (`app_settings`/`openAppSettings`: verify package).
- Register the device token after login (and on `onTokenRefresh`), send to backend with platform, app version, locale, timezone; unregister on logout. Tokens are per install; never treat as user identity.
- Three app states to handle: foreground (`onMessage`: FCM shows nothing, display in-app UI or a local notification), background (system tray shows `notification` messages; tap → `onMessageOpenedApp`), terminated (tap → `getInitialMessage()`).
- Background handler must be a top-level/static function annotated `@pragma('vm:entry-point')`, initialize Firebase inside it, and do no UI work.
- Use `notification` payload for user-visible alerts (system displays it) and `data` for routing/sync; use data-only messages (high priority, `content-available`) only for silent sync, with delivery treated as best effort.
- Android: create notification channels (importance, sound) before posting; one channel per user-controllable category; set default channel in manifest metadata; small monochrome icon + accent color.
- iOS: enable Push Notifications + Background Modes (remote notifications) capabilities; upload an APNs auth key (.p8) to Firebase; test on a physical device; set `FirebaseAppDelegateProxyEnabled` default and handle APNs token before FCM token (`getAPNSToken`).
- Route from notifications through the router with a validated path in `data['route']`; reject unknown routes. Wait for auth/session restore before navigating.
- Deduplicate and group: collapse keys (`collapse_key`/`apns-collapse-id`), thread IDs, update-in-place with same notification id.
- Do not put secrets/PII in payloads (lock screens show them); rich/private content fetched after tap or via notification service extension (iOS).
- Backend sends via FCM HTTP v1 with a service account (Laravel: a Firebase admin package or HTTP v1 client; Serverpod: HTTP v1 from a future call/endpoint). Keep credentials server-side only. Remove tokens on `UNREGISTERED` errors.
- Test matrix: foreground/background/terminated × Android/iOS × permission states × logged in/out × cold-start deep link.

## Decision table

| Need | Use |
|---|---|
| Remote push | FCM (APNs for iOS via FCM) |
| Scheduled reminders, no server | `flutter_local_notifications` zoned schedule (+ exact alarm permission policy on Android) |
| Per-topic broadcast | FCM topics (`subscribeToTopic`); per-user targeting via tokens |
| Silent background refresh | data message + short work; or periodic WorkManager (best effort) |
| Rich media / mutable content | iOS Notification Service Extension (native, Xcode), Android `BigPictureStyle` |
| Non-Firebase push | OneSignal/others or native APNs/FCM plugins (verify) |

## References

| File | Read when |
|---|---|
| `references/firebase-fcm-setup.md` | FlutterFire configuration, Android/iOS capabilities, APNs keys, permission flows, token lifecycle, backend contract |
| `references/message-handling.md` | foreground/background/terminated code, payload design, local notifications, channels, deep-link routing, testing and debugging |
