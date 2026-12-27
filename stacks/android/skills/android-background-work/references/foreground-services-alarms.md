# Foreground services, alarms and background limits

Read when: adding a foreground service, notifications, exact alarms, FCM-triggered work, or diagnosing background restrictions. Facts per developer.android.com background work docs; Android 14-17 behavior (verify per release, restrictions tighten each year).

## Foreground service (FGS)
Manifest:
```xml
<uses-permission android:name="android.permission.FOREGROUND_SERVICE"/>
<uses-permission android:name="android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK"/>
<service android:name=".PlayerService" android:exported="false" android:foregroundServiceType="mediaPlayback"/>
```
Start:
```kotlin
class PlayerService : LifecycleService() {
    override fun onStartCommand(i: Intent?, f: Int, id: Int): Int {
        super.onStartCommand(i, f, id)
        ServiceCompat.startForeground(this, 1, buildNotification(), ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK)
        return START_NOT_STICKY
    }
}
ContextCompat.startForegroundService(ctx, Intent(ctx, PlayerService::class.java))
```
| Type | Typical use | Notes |
|---|---|---|
| `mediaPlayback` | music/video | with MediaSession (Media3 `MediaSessionService` does this) |
| `location` | navigation/tracking | needs location permission granted, while-in-use start |
| `dataSync` | upload/download sync | API 35+: time-limited (~6 h/24 h), `onTimeout` callback must stop; consider WorkManager/UIDT |
| `camera`/`microphone` | capture | permission + must start while visible |
| `shortService` | <3 min critical task | no notification-time requirement beyond short, must stop on timeout |
| `specialUse` | none fit | explain in Play declaration; review risk |
| `health`, `remoteMessaging`, `connectedDevice`, `phoneCall`, `mediaProjection`, `systemExempted` | specific | each needs its permission and Play declaration |
Rules:
- Pick the narrowest type; multiple types allowed with `|`. Play Console requires an FGS declaration form and video for some types (verify).
- Call `startForeground` ≤ 5 s after start; implement `onTimeout(startId, fgsType)` (API 35+) to stop gracefully.
- Background start restrictions (API 31+): allowed only with exemptions (user-visible activity, high-priority FCM, exact alarm, notification action tap, etc.). Otherwise use expedited WorkManager.
- Stop with `stopSelf()` when finished; `START_NOT_STICKY` unless restart is semantically required.
- Notification channel mandatory (API 26+); ongoing, with a Stop action. Users can dismiss FGS notifications on 14+: do not rely on it staying.

## Notifications
```kotlin
val ch = NotificationChannel("sync", "Sync", NotificationManager.IMPORTANCE_LOW)
ctx.getSystemService<NotificationManager>()!!.createNotificationChannel(ch)
```
- One channel per user-controllable category; names translated; importance reflects urgency (users can override).
- API 33+: request `POST_NOTIFICATIONS` after context (e.g., after first meaningful action), show rationale on denial, deep-link to settings with `Settings.ACTION_APP_NOTIFICATION_SETTINGS`.
- `PendingIntent.FLAG_IMMUTABLE` unless you need mutable; explicit intents only.
- Progress notifications update at most ~1/s; group (`setGroup`) for many.

## Alarms
| Need | API |
|---|---|
| Reminder user set (clock/calendar) | `setAlarmClock` (exempt, shows icon) or exact with `USE_EXACT_ALARM` (clock/calendar apps only) |
| Exact but non-alarm | `SCHEDULE_EXACT_ALARM` (user-grantable special access; `canScheduleExactAlarms()`; handle `ACTION_SCHEDULE_EXACT_ALARM_PERMISSION_STATE_CHANGED`) |
| Approximate | `setWindow`/`setInexactRepeating`, or WorkManager |
- Alarms are lost on reboot/app update: reschedule from `BOOT_COMPLETED` and `MY_PACKAGE_REPLACED` receivers (direct-boot aware only if needed).
- Do real work in the receiver via `goAsync()` (max ~10 s) or enqueue WorkManager.
- Play restricts exact-alarm permission to apps whose core function needs it (verify policy).

## Doze and standby
- Doze defers jobs, alarms (except `setAlarmClock`/`setExactAndAllowWhileIdle` limited), network; high-priority FCM temporarily exempts.
- App standby buckets (active, working set, frequent, rare, restricted) throttle jobs/alarms/FCM; restricted bucket after heavy battery use or user restriction.
- Do not ask users to disable battery optimization (`REQUEST_IGNORE_BATTERY_OPTIMIZATIONS`) unless the app category is permitted by Play.
- `ApplicationExitInfo` (API 30+) tells why the process died last time (OOM, ANR, excessive resource usage): log at startup.

## FCM-triggered work
- High-priority data message -> `FirebaseMessagingService.onMessageReceived` (≈10 s): enqueue expedited WorkManager with IDs; do no network in the handler.
- Normal priority may be delayed in Doze; collapse keys to avoid floods; `onNewToken` -> upload token via WorkManager.
- Don't use FCM as a polling replacement.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `SecurityException: Starting FGS without foregroundServiceType` | type missing for targetSdk 34+ | declare type + permission |
| `ForegroundServiceDidNotStartInTimeException` | `startForeground` too late | call first thing in `onStartCommand`/`onCreate` |
| Service killed on API 35 after hours | `dataSync` timeout | handle `onTimeout`, or WorkManager/UIDT |
| Alarm fires late | inexact/standby | `setAlarmClock` for user-facing alarms |
| No notification shown | channel muted or permission denied | check `areNotificationsEnabled()` + channel importance |
| Play rejection for FGS type | undeclared/unjustified | complete Play declaration; use right type |

## Checklist
- [ ] Narrowest FGS type, permission, declaration done
- [ ] `onTimeout` handled; stops itself
- [ ] Notification channels + runtime permission flow
- [ ] Alarms rescheduled after boot/update; exact alarms justified
