# Room and DataStore

Read when: designing the local database, writing migrations, or storing settings/small state. Targets Room 2.8.x (stable at 2026-12) and DataStore 1.3 (verify). A separate `room3` artifact line (3.0.x) exists: check the Room release page before choosing; the APIs below are Room 2.8.

## Room setup
```kotlin
plugins { alias(libs.plugins.ksp); alias(libs.plugins.room) }   // androidx.room Gradle plugin
room { schemaDirectory("$projectDir/schemas") }                 // commit schemas/
dependencies { implementation(libs.room.runtime); implementation(libs.room.ktx); ksp(libs.room.compiler); testImplementation(libs.room.testing) }
```
```kotlin
@Entity(tableName = "feed", indices = [Index("updatedAt"), Index(value = ["authorId", "id"], unique = true)])
data class FeedEntity(@PrimaryKey val id: String, val title: String, val authorId: String, val updatedAt: Long)

@Dao interface FeedDao {
    @Query("SELECT * FROM feed ORDER BY updatedAt DESC") fun observeAll(): Flow<List<FeedEntity>>
    @Query("SELECT * FROM feed WHERE id = :id") suspend fun get(id: String): FeedEntity?
    @Upsert suspend fun upsertAll(items: List<FeedEntity>)
    @Query("DELETE FROM feed") suspend fun clear()
    @Transaction suspend fun replaceAll(items: List<FeedEntity>) { clear(); upsertAll(items) }
}

@Database(entities = [FeedEntity::class], version = 3, exportSchema = true,
          autoMigrations = [AutoMigration(from = 1, to = 2), AutoMigration(from = 2, to = 3, spec = Mig23::class)])
@TypeConverters(Converters::class)
abstract class AppDb : RoomDatabase() { abstract fun feedDao(): FeedDao }
```
Provide as `@Singleton` via `Room.databaseBuilder(ctx, AppDb::class.java, "app.db").addMigrations(...).build()`; never create multiple instances.

## Rules
- DAO reads return `Flow` (or `PagingSource`); writes are `suspend`; Room moves them off main. No `allowMainThreadQueries`.
- Relations: `@Embedded` + `@Relation` in a POJO, not entity-in-entity; fetch with `@Transaction`.
- Money as integer minor units; timestamps as epoch millis/`Instant` converter; enums stored by stable code, not ordinal.
- Index every column in WHERE/JOIN/ORDER BY on big tables; check with `EXPLAIN QUERY PLAN`.
- Large blobs/images: files, store the path.
- Don't expose entities to UI; map to models.

## Migrations
| Change | Approach |
|---|---|
| add column with default, add table | `AutoMigration` |
| rename/delete column/table | `AutoMigration` + `@RenameColumn`/`@DeleteColumn` spec |
| change type, split tables, data backfill | manual `Migration(from,to)` with SQL |
| Anything in production | never `fallbackToDestructiveMigration()`; if cache-only data, scope with `fallbackToDestructiveMigrationOnDowngrade` deliberately |
Test with `MigrationTestHelper` and exported schema JSONs:
```kotlin
@get:Rule val helper = MigrationTestHelper(InstrumentationRegistry.getInstrumentation(), AppDb::class.java)
@Test fun migrate2to3() { helper.createDatabase("t", 2).apply { execSQL("INSERT ..."); close() }
    helper.runMigrationsAndValidate("t", 3, true, MIGRATION_2_3) }
```

## Encryption / backup
- Sensitive local DB: SQLCipher (`net.zetetic:sqlcipher-android`) via `SupportOpenHelperFactory`, key wrapped by Keystore; otherwise rely on app sandbox + `allowBackup=false`/`dataExtractionRules`.
- Declare `android:dataExtractionRules` (API 31+) and `fullBackupContent` to exclude DB/prefs with tokens.

## DataStore
| Need | API |
|---|---|
| key-value prefs | `preferencesDataStore("settings")` |
| typed, structured | `DataStoreFactory.create(serializer = JsonSerializer, produceFile = {...})` (kotlinx.serialization) |
| migrate from SharedPreferences | `produceMigrations = { listOf(SharedPreferencesMigration(it, "old")) }` |
```kotlin
val Context.settings by preferencesDataStore("settings")
class SettingsRepo @Inject constructor(@ApplicationContext private val ctx: Context) {
    private val THEME = stringPreferencesKey("theme")
    val theme: Flow<String> = ctx.settings.data.catch { if (it is IOException) emit(emptyPreferences()) else throw it }
        .map { it[THEME] ?: "system" }
    suspend fun setTheme(v: String) = ctx.settings.edit { it[THEME] = v }
}
```
- One DataStore instance per file per process (property delegate at top level; multi-process needs `MultiProcessDataStoreFactory`).
- Not for relational/large data, not for secrets (use Keystore-wrapped encryption).
- Reads in `Application.onCreate` with `runBlocking` block startup: preload async or show splash until first emit.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `IllegalStateException: Room cannot verify the data integrity` | schema changed without version bump | bump version + migration |
| `Migration didn't properly handle` | SQL mismatch with entity | compare with `schemas/<v>.json`; fix column types/defaults/indices |
| Flow emits on every table write | query observes whole table | narrow query; `distinctUntilChanged` |
| `IllegalStateException: There are multiple DataStores` | two instances same file | single top-level delegate |
| Slow first query after launch | DB opens lazily on main | build in background, warm via App Startup or first repo call off-main |

## Checklist
- [ ] `exportSchema` true; schemas committed; migration tests green
- [ ] No destructive fallback for user data
- [ ] Indices cover hot queries; transactions for multi-step writes
- [ ] Backup/extraction rules exclude sensitive stores
