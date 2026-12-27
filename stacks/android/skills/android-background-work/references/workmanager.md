# WorkManager in production

Read when: writing, scheduling, observing, testing or debugging WorkManager jobs. Targets androidx.work 2.12.x (verify).

## Dependencies
```toml
androidx-work-runtime-ktx = { module = "androidx.work:work-runtime-ktx", version.ref = "work" }
androidx-work-testing = { module = "androidx.work:work-testing", version.ref = "work" }
```

## Worker
```kotlin
@HiltWorker
class SyncWorker @AssistedInject constructor(
    @Assisted ctx: Context, @Assisted params: WorkerParameters,
    private val repo: FeedRepository,
) : CoroutineWorker(ctx, params) {
    override suspend fun doWork(): Result = try {
        repo.pushPending(); repo.refresh().getOrThrow()
        Result.success(workDataOf("synced" to System.currentTimeMillis()))
    } catch (e: CancellationException) { throw e }
    catch (e: IOException) { if (runAttemptCount < 5) Result.retry() else Result.failure() }
    catch (e: Exception) { Result.failure() }

    override suspend fun getForegroundInfo(): ForegroundInfo = ForegroundInfo(
        NOTIF_ID, notification(), if (Build.VERSION.SDK_INT >= 29) ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC else 0)
}
```
`getForegroundInfo` is required for expedited work on API < 31 and for `setForeground`. Worker is killed after ~10 min (and sooner when constraints stop being met); do chunked work that can resume.

## Scheduling
```kotlin
val constraints = Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).setRequiresBatteryNotLow(true).build()

// periodic (>= 15 min; flex window optional)
val periodic = PeriodicWorkRequestBuilder<SyncWorker>(6, TimeUnit.HOURS, 30, TimeUnit.MINUTES)
    .setConstraints(constraints).setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 30, TimeUnit.SECONDS).build()
WorkManager.getInstance(ctx).enqueueUniquePeriodicWork("sync", ExistingPeriodicWorkPolicy.KEEP, periodic)

// one-off, expedited, falls back to normal if quota exhausted
val once = OneTimeWorkRequestBuilder<UploadWorker>()
    .setInputData(workDataOf("itemId" to id)).setExpedited(OutOfQuotaPolicy.RUN_AS_NON_EXPEDITED_WORK_REQUEST)
    .setConstraints(constraints).addTag("upload").build()
WorkManager.getInstance(ctx).enqueueUniqueWork("upload-$id", ExistingWorkPolicy.KEEP, once)

// chain with input merge
wm.beginWith(listOf(compressA, compressB)).then(upload).then(notify).enqueue()
```
- Schedule at app start idempotently (`KEEP`) from an `Initializer`/`Application`; not from every screen.
- `ExistingWorkPolicy`: `KEEP` (ignore new), `REPLACE` (cancel old), `APPEND_OR_REPLACE` (queue after; failed prev doesn't block), `APPEND` (cancelled/failed predecessor cancels successors).
- Expedited work cannot have initial delay; cannot be periodic; no `setRequiresDeviceIdle`/charging constraints (verify).
- Content URI triggers: `Constraints.Builder().addContentUriTrigger(uri, true)`.

## Observe
```kotlin
fun syncState(): Flow<SyncState> = WorkManager.getInstance(ctx).getWorkInfosForUniqueWorkFlow("sync")
    .map { it.firstOrNull()?.state.toSyncState() }
```
Progress: `setProgress(workDataOf("p" to 40))` in worker; read `WorkInfo.progress`.

## Cancel and clean up
`cancelUniqueWork("sync")`, `cancelAllWorkByTag("upload")`; on logout cancel user-scoped work and `pruneWork()`. Workers writing files must tolerate partial files (write to temp, rename).

## Setup with Hilt (custom initialization)
Disable default initializer, implement `Configuration.Provider` returning `HiltWorkerFactory` (see Hilt setup in the architecture skill), set `setMinimumLoggingLevel(Log.INFO)` in debug. On-demand init means the first `getInstance` call initializes it: avoid calling on cold-start critical path.

## Testing
```kotlin
@Before fun init() { WorkManagerTestInitHelper.initializeTestWorkManager(ctx, Configuration.Builder().setExecutor(SynchronousExecutor()).build()) }
@Test fun periodicRunsWhenConstraintsMet() {
    val req = OneTimeWorkRequestBuilder<SyncWorker>().setConstraints(c).build()
    wm.enqueue(req).result.get()
    WorkManagerTestInitHelper.getTestDriver(ctx)!!.setAllConstraintsMet(req.id)
    assertEquals(WorkInfo.State.SUCCEEDED, wm.getWorkInfoById(req.id).get().state)
}
```
Unit-test worker logic with `TestListenableWorkerBuilder<SyncWorker>(ctx).setWorkerFactory(factory).build().doWork()`.

## Debug
- `adb shell dumpsys jobscheduler | grep <pkg>`; Studio **App Inspection > Background Task Inspector** (graph, states, retries).
- `adb shell cmd jobscheduler run -f <pkg> <jobId>` to force-run.
- Standby: `adb shell am set-standby-bucket <pkg> rare`.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Work never runs | constraints unmet, restricted bucket, battery saver | check inspector; relax constraints |
| Duplicate periodic jobs | `enqueue` instead of unique | `enqueueUniquePeriodicWork` |
| `Could not instantiate Worker` | constructor/Hilt factory mismatch | `@HiltWorker` + custom config + remove default initializer |
| Crash `ForegroundServiceStartNotAllowed` | FGS start from background | expedited work or user action |
| Retries forever | always `Result.retry()` | cap on `runAttemptCount` |
| Periodic runs less often than set | OS batching/standby | acceptable: design for approximate |
| Results lost | large `Data` | store in DB/file, pass ID |

## Checklist
- [ ] Idempotent workers; unique names; constraints set
- [ ] Backoff + attempt cap; failure surfaced to user where relevant
- [ ] Cancel user work on logout
- [ ] Tested with TestDriver and on a device with Doze
