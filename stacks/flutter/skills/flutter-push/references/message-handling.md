# Message handling, local notifications and deep links

Read when: implementing receive/tap handling for all app states, showing foreground/local notifications, scheduling reminders, routing from taps, or testing push.
Targets: firebase_messaging, flutter_local_notifications (init signature changed in recent majors; verify), go_router 18, Riverpod 3.

## Handlers

```dart
@pragma('vm:entry-point')
Future<void> firebaseMessagingBackgroundHandler(RemoteMessage message) async {
  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);   // new isolate: re-init
  // No UI, no Riverpod scope. Persist minimal info (e.g. SharedPreferencesAsync) or trigger sync scheduling.
}

class PushService {
  PushService(this._router, this._local);
  final GoRouter _router; final LocalNotifications _local;

  Future<void> init() async {
    FirebaseMessaging.onMessage.listen(_onForeground);
    FirebaseMessaging.onMessageOpenedApp.listen((m) => _open(m.data));                   // tapped while backgrounded
    final initial = await FirebaseMessaging.instance.getInitialMessage();               // cold start from tap
    if (initial != null) _pending = initial.data;
    await _local.init(onTap: (payload) => _open(jsonDecode(payload ?? '{}') as Map<String, dynamic>));
  }

  Future<void> _onForeground(RemoteMessage m) async {
    if (_isCurrentlyViewing(m.data)) return;                                            // suppress when user already on that screen
    final n = m.notification;
    if (n != null) await _local.show(id: m.data['id'].hashCode, title: n.title, body: n.body, payload: jsonEncode(m.data), channelId: m.data['channel'] ?? 'general');
    ref.invalidate(...);                                                                // refresh affected data
  }

  Map<String, dynamic>? _pending;
  void onAppReady() { if (_pending != null) { _open(_pending!); _pending = null; } }   // call after auth restore + router ready
  void _open(Map<String, dynamic> data) {
    final route = data['route'] as String?;
    if (route == null || !RouteAllowList.isAllowed(route)) return;                      // validate!
    _router.go(route);                                                                  // or push
  }
}
```
Rules:
- Cold-start tap: `getInitialMessage()` only returns once; hold the target until auth is `Authenticated` and the router is mounted, then navigate (or stash through login using `from`).
- A tap on a local notification arrives via the plugin callback and `getNotificationAppLaunchDetails()` at cold start (verify API name).
- `onMessage` stream must be subscribed once (keep alive provider/service), not in widget `build`.
- iOS foreground: if `setForegroundNotificationPresentationOptions` is on, the OS shows the banner and you must not also show a local one.

## Payload design

| Field | Use |
|---|---|
| `notification.title/body` | what the system tray shows (keep short, no PII) |
| `data.route` | in-app path starting with `/`, validated against an allow-list |
| `data.id` | entity id for fetching; also dedupe key |
| `data.type` | maps to channel/category and analytics |
| `data.v` | payload version |
All `data` values are strings. Max payload 4 KB. Do not trust it: re-fetch entity and enforce authorization on the API.

## Local notifications

```dart
class LocalNotifications {
  final _p = FlutterLocalNotificationsPlugin();
  Future<void> init({required void Function(String?) onTap}) async {
    const android = AndroidInitializationSettings('@drawable/ic_stat_notification');
    const ios = DarwinInitializationSettings(requestAlertPermission: false, requestBadgePermission: false, requestSoundPermission: false);   // we ask elsewhere
    await _p.initialize(
      const InitializationSettings(android: android, iOS: ios),                       // newer majors use named parameter `settings:` (verify)
      onDidReceiveNotificationResponse: (r) => onTap(r.payload),
      onDidReceiveBackgroundNotificationResponse: notificationTapBackground,          // top-level @pragma('vm:entry-point')
    );
    await _p.resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>()?.createNotificationChannel(
      const AndroidNotificationChannel('general', 'General', importance: Importance.defaultImportance));
    await _p.resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>()?.createNotificationChannel(
      const AndroidNotificationChannel('messages', 'Messages', importance: Importance.high));
  }
  Future<void> show({required int id, String? title, String? body, String? payload, String channelId = 'general'}) =>
      _p.show(id, title, body, NotificationDetails(android: AndroidNotificationDetails(channelId, channelId), iOS: const DarwinNotificationDetails()), payload: payload);   // signature varies by major (verify)
}
```
Scheduling (reminders): `zonedSchedule` with `tz` (timezone package, `tz.initializeTimeZones()`, set local via `flutter_timezone`: verify), `androidScheduleMode: AndroidScheduleMode.inexactAllowWhileIdle` by default; exact alarms (`SCHEDULE_EXACT_ALARM`/`USE_EXACT_ALARM`) are restricted on Android 13+/14+ and need Play policy justification: use only for alarm/calendar apps. Reschedule after reboot (`RECEIVE_BOOT_COMPLETED` receiver from the plugin) and after timezone changes. iOS limit: 64 pending local notifications.

## Channels and categories (Android)

| Channel | Importance | Examples |
|---|---|---|
| messages | high (heads-up) | chat, direct mentions |
| orders | default | status updates |
| marketing | low | promos (off by default, user-controlled) |
Importance cannot be raised by the app after creation; to change, create a new channel id. Localize channel names. Link in-app settings to system channel settings (`openNotificationSettings` via intent: verify).

## Actions, badges, grouping

- Action buttons: `AndroidNotificationAction` / `DarwinNotificationCategory`; handle in the tap callbacks with `actionId`; background actions run in an isolate (top-level handler).
- Badge count: iOS via `aps.badge` (server computes unread) or `FlutterAppBadger`-style plugin (verify); Android badges follow notifications.
- Grouping: Android `groupKey` + summary; iOS `thread-id`.
- Update/cancel: reuse `id`/`tag`; cancel when the item is read in app (`cancel(id)`), including on other devices via silent push.

## Silent / data-only sync

Android: high-priority data message wakes the handler for ~10–20 s; iOS: `content-available` is throttled and not guaranteed (not delivered if user force-quit, low power, or budget exceeded). Only trigger a sync check (`pull` + schedule), never depend on it for correctness; reconcile on app open.

## Testing and debugging

| Goal | How |
|---|---|
| Send test | Firebase Console test message to a token; or `curl` with an OAuth token from `gcloud auth print-access-token` to HTTP v1 |
| iOS simulator payload | `xcrun simctl push booted com.example.app payload.apns` (aps JSON) |
| Android tap routing | `adb shell am start` with extras is not the same; use real FCM |
| Unit test routing | `PushService._open` with fake router and allow-list cases (unknown route, malformed, unauthenticated) |
| Widget test | inject a `PushEvents` stream controller (wrap FirebaseMessaging behind an interface) |
Abstract `FirebaseMessaging` behind a `PushGateway` interface to test handling without platform channels.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Tap does nothing on cold start | navigate before router/auth ready | stash + `onAppReady` |
| Foreground shows nothing (Android) | FCM does not display in foreground | local notification |
| Duplicate banners (iOS) | presentation options + local show | pick one |
| Background handler not running | not top-level / missing entry-point pragma / Firebase not initialized | fix |
| Reminder lost after reboot | no boot receiver/reschedule | enable and reschedule |
| Exact alarm crash/denial | permission policy | inexact or request via settings with justification |
| Open redirect via payload | unvalidated `route` | allow-list |

## Checklist

- [ ] Handlers for foreground, opened-from-background, initial message, background isolate
- [ ] Route allow-list; navigation deferred until app ready
- [ ] Channels created, localized; icon/color set
- [ ] Silent push treated as best effort with reconcile on open
- [ ] PushGateway abstraction with unit tests for routing
