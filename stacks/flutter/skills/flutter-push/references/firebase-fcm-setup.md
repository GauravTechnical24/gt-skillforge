# Firebase / FCM setup, permissions and tokens

Read when: configuring push for the first time, debugging "no token / no delivery", or designing the token registration contract with the backend.
Targets: firebase_core + firebase_messaging (verify versions), FlutterFire CLI, Android API 33+ notification permission, iOS APNs. Firebase console UI changes: verify steps against docs (firebase.google.com/docs/cloud-messaging/flutter/client).

## Install

```
dart pub global activate flutterfire_cli
flutterfire configure --project=<firebase-project-id>       # generates lib/firebase_options.dart + native config
flutter pub add firebase_core firebase_messaging flutter_local_notifications
```
Per flavor (dev/stg/prod): separate Firebase projects/apps; run `flutterfire configure` per flavor with `--out=lib/firebase_options_dev.dart --ios-bundle-id=... --android-app-id=...`; pick options in each flavor entrypoint. `google-services.json`/`GoogleService-Info.plist` contain public client config (not secrets) but still keep per-flavor placement (`android/app/src/<flavor>/`, iOS build phase/schemes).

## Android

- Gradle: Google services plugin applied by FlutterFire config; AGP 9 compatible plugin versions (verify with FlutterFire docs).
- Manifest:
```xml
<uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>
<application ...>
  <meta-data android:name="com.google.firebase.messaging.default_notification_channel_id" android:value="general"/>
  <meta-data android:name="com.google.firebase.messaging.default_notification_icon" android:resource="@drawable/ic_stat_notification"/>
  <meta-data android:name="com.google.firebase.messaging.default_notification_color" android:resource="@color/brand"/>
</application>
```
- Small icon: white-on-transparent vector/PNG, not the launcher icon.
- Create the default channel at startup (local notifications plugin `createNotificationChannel`) because FCM uses it only if it exists.
- Android 13+: request permission at runtime (`requestPermission()` covers it via the plugin; verify) ; users can deny permanently → settings.
- Battery/OEM restrictions can delay delivery; use high priority only for user-visible urgent messages.

## iOS

1. Xcode → Signing & Capabilities: **Push Notifications**, **Background Modes → Remote notifications**.
2. Apple Developer: create APNs Auth Key (.p8) once, upload to Firebase Console → Project settings → Cloud Messaging with Key ID + Team ID (works for all apps; keep the file in a secrets manager).
3. Run on a physical device (simulators can receive pushes via Xcode 14+ drag/`xcrun simctl push` for testing payloads, but not APNs tokens: verify limitations).
4. Swizzling: default enabled; if disabled (`FirebaseAppDelegateProxyEnabled=NO`) forward APNs token and notifications manually.
5. Foreground presentation options: `FirebaseMessaging.instance.setForegroundNotificationPresentationOptions(alert: true, badge: true, sound: true)`.
6. Provisional authorization (quiet delivery) via `requestPermission(provisional: true)` to defer the prompt.
7. SPM/CocoaPods: Flutter 3.50 defaults to Swift Package Manager; check each Firebase plugin supports SPM (verify) before migrating.

## Initialization

```dart
Future<void> bootstrap() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);
  FirebaseMessaging.onBackgroundMessage(firebaseMessagingBackgroundHandler);   // register before runApp
  runApp(const ProviderScope(child: App()));
}
```

## Permission flow

```dart
Future<NotificationPermission> ensurePermission() async {
  final s = await FirebaseMessaging.instance.getNotificationSettings();
  if (s.authorizationStatus == AuthorizationStatus.notDetermined) {
    final r = await FirebaseMessaging.instance.requestPermission(alert: true, badge: true, sound: true);
    return map(r.authorizationStatus);
  }
  return map(s.authorizationStatus);          // authorized | provisional | denied
}
```
UX: pre-prompt screen explaining value → system prompt; if denied: in-app toggle shows "Enable in settings" (open app settings). Respect per-category preferences stored on server (marketing vs transactional). Re-check status on app resume (user may change in settings) and update server.

## Token lifecycle

```dart
@Riverpod(keepAlive: true)
class PushRegistration extends _$PushRegistration {
  StreamSubscription<String>? _sub;
  @override
  Future<void> build() async {
    final auth = ref.watch(authProvider);
    ref.onDispose(() => _sub?.cancel());
    if (auth is! Authenticated) return;
    if (await ensurePermission() == NotificationPermission.denied) return;
    final fcm = FirebaseMessaging.instance;
    if (Platform.isIOS) { await fcm.getAPNSToken(); }                // may be null briefly; retry with delay
    final token = await fcm.getToken();
    if (token != null) await _register(token);
    _sub = fcm.onTokenRefresh.listen(_register);
  }
  Future<void> _register(String token) => ref.read(pushApiProvider).registerDevice(
        token: token, platform: Platform.operatingSystem, appVersion: appVersion,
        locale: ref.read(localeProvider)?.toLanguageTag(), timezone: DateTime.now().timeZoneName);
}
```
- Re-register when user changes, locale changes, permission state changes; backend upserts by (user, token) and removes tokens from other users.
- Unregister on logout (`deleteToken()` optional to invalidate) and when permission revoked.
- Never block UI on token retrieval; failures retry with backoff on next resume.

## Backend contract

| Endpoint | Body |
|---|---|
| `PUT /v1/devices/{installId}` | `{token, platform, app_version, locale, timezone, notifications_enabled}` |
| `DELETE /v1/devices/{installId}` | on logout |
| `GET/PUT /v1/notification-preferences` | categories on/off |
Server sends via FCM HTTP v1 (`POST https://fcm.googleapis.com/v1/projects/<id>/messages:send`) with OAuth service-account token (server only). Laravel: use a maintained Firebase admin/HTTP v1 package or Guzzle + Google auth (verify package choice); queue sends. Serverpod: call HTTP v1 from an endpoint/future call using a service account loaded from server passwords/config, never shipped in the app. Handle responses: `UNREGISTERED`/`INVALID_ARGUMENT` → delete token; 429/5xx → retry with backoff. Message example:
```json
{"message":{"token":"<fcm-token>","notification":{"title":"New message","body":"Ana: Lunch?"},
 "data":{"route":"/chats/42","id":"m_981"},
 "android":{"priority":"high","notification":{"channel_id":"messages","tag":"chat-42"}},
 "apns":{"headers":{"apns-collapse-id":"chat-42"},"payload":{"aps":{"thread-id":"chat-42","sound":"default"}}}}}
```

## Topics and segmentation

Topics fit broadcast (news, locale/region). Subscribe/unsubscribe on preference change and logout; avoid per-user topics (use tokens). Topic names must not embed PII.

## Verify delivery

| Check | How |
|---|---|
| Token valid | send from Firebase Console → Cloud Messaging → "Send test message" |
| APNs issues | Firebase console delivery report; token `null` on iOS = capability/key/profile missing |
| Android tray silent | channel missing/low importance, permission denied, battery saver, wrong small icon |
| Data-only not arriving iOS | `content-available:1`, background modes, low-power mode throttling |
| Per-device debug | `adb logcat | grep -i FCM`, Xcode console |

## Privacy

Disclose push token collection in privacy policy/Play Data safety; honor consent for marketing; no PII in payloads; allow opt-out per category; delete tokens on account deletion.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| iOS no token | missing capability/APNs key/real device | fix setup; wait for APNs token |
| Android 13 no notifications | permission not requested | runtime request |
| Works debug, not release (Android) | missing SHA or minify stripping | check proguard/R8 rules for Firebase (default consumer rules usually fine) |
| Same device receives for old user | token not unregistered on logout | unregister + server dedupe |
| Background handler crashes | uses plugins before init / non top-level | top-level + `@pragma('vm:entry-point')` + init Firebase |
| Duplicate notifications | both FCM and local show in foreground | decide one path |

## Checklist

- [ ] Per-flavor Firebase configs; APNs key uploaded
- [ ] Permission requested in context; denied path handled
- [ ] Token register/refresh/unregister tied to auth lifecycle
- [ ] Channels/icons configured; payload contract documented
- [ ] Backend prunes invalid tokens; no secrets in app
