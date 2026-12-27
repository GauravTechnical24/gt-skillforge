---
name: android-background-work
description: Use for Android background tasks: WorkManager (periodic, expedited, chained), foreground services and types, alarms, Doze limits, notifications, boot and sync work, job constraints.
---

# Android background work

## Choose the mechanism
| Need | Use |
|---|---|
| Deferrable, must finish eventually (sync, upload, cleanup) | **WorkManager** `OneTimeWorkRequest` / `PeriodicWorkRequest` (min 15 min) |
| Start now, short, user-initiated, survives app exit | WorkManager **expedited** (`setExpedited`) |
| User-visible ongoing task (media, navigation, long upload) | **Foreground service** with declared type + notification (or WorkManager `setForeground`) |
| Long user-initiated transfer | User-initiated data transfer job (`JobScheduler` UIDT, API 34+) or foreground service `dataSync` rules (verify limits) |
| Exact time (alarm clock, calendar) | `AlarmManager` `setAlarmClock` / exact alarms with permission; otherwise inexact |
| While app is open | coroutine in `viewModelScope`/`lifecycleScope` |
| Push-triggered work | FCM high-priority message -> enqueue WorkManager; keep handler < 10 s |

## Quick rules
- Workers are `CoroutineWorker`; inject with `@HiltWorker`; must be idempotent (may run twice or be retried).
- Unique work for anything repeating: `enqueueUniqueWork(name, KEEP/REPLACE/APPEND_OR_REPLACE, req)` and `enqueueUniquePeriodicWork(name, KEEP, req)`.
- Declare `Constraints` (network type, battery not low, storage not low, charging) instead of checking in code.
- Return `Result.retry()` only for transient errors, with `setBackoffCriteria(EXPONENTIAL, 30s)`; cap attempts via `runAttemptCount` then `failure`.
- Pass small data (IDs) via `Data` (<10 KB); read the rest from Room.
- Observe progress/state through `WorkInfo` Flow (`getWorkInfosForUniqueWorkFlow`) and expose via repository.
- Foreground service: declare `android:foregroundServiceType` in the manifest and matching `FOREGROUND_SERVICE_<TYPE>` permission; call `startForeground` within 5 s; you cannot start from background except allowed exemptions.
- Notification permission (API 33+) is runtime `POST_NOTIFICATIONS`: ask in context; FGS still runs if denied but notification is hidden in the drawer.
- Exact alarms: `SCHEDULE_EXACT_ALARM` is denied by default for new installs on API 33+/34+; use only for alarm/calendar apps; check `canScheduleExactAlarms()`.
- Boot: `RECEIVE_BOOT_COMPLETED` only to reschedule alarms; WorkManager persists itself.
- Respect Doze/App Standby buckets: no polling; use push + WorkManager; test with `adb shell dumpsys deviceidle force-idle`.
- Never use deprecated `JobIntentService`, `IntentService`, background `Service` for work; no `GlobalScope`.
- Test with `WorkManagerTestInitHelper` and `TestListenableWorkerBuilder`.

## References
| File | Read when |
|---|---|
| `references/workmanager.md` | implementing workers, chains, periodic sync, constraints, observing, testing, Hilt setup, debugging |
| `references/foreground-services-alarms.md` | foreground service types, notifications and permissions, alarms, Doze/standby, FCM-triggered work, policy limits |
