# Preferences, secure storage, files and cache

Read when: persisting settings, tokens or files, designing cache/TTL policy, handling logout cleanup or backup exclusion.
Targets: shared_preferences (async API; the legacy `SharedPreferences.getInstance()` API is being phased out: verify), flutter_secure_storage (verify major version options), path_provider. Platform threat-model details belong to the security skill.

## Typed settings repository (shared_preferences)

```dart
abstract interface class SettingsStore {
  Future<String?> getString(String key);
  Future<void> setString(String key, String value);
  Future<void> remove(String key);
}

class PrefsSettingsStore implements SettingsStore {
  PrefsSettingsStore([SharedPreferencesAsync? prefs]) : _p = prefs ?? SharedPreferencesAsync();
  final SharedPreferencesAsync _p;
  @override Future<String?> getString(String k) => _p.getString(k);
  @override Future<void> setString(String k, String v) => _p.setString(k, v);
  @override Future<void> remove(String k) => _p.remove(k);
}

abstract final class Keys { static const themeMode = 'theme_mode'; static const locale = 'locale'; static const onboardingDone = 'onboarding_done_v2'; }
```
Synchronous reads for first-frame needs (theme, locale): `SharedPreferencesWithCache.create(cacheOptions: SharedPreferencesWithCacheOptions(allowList: {Keys.themeMode, Keys.locale}))` in bootstrap before `runApp`, then `getString` is sync (verify class names in installed version). Tests: `SharedPreferences.setMockInitialValues({...})` for legacy API; for async API use `SharedPreferencesAsyncPlatform.instance = InMemorySharedPreferencesAsync.empty()` (verify) .

Rules: namespace keys (`user.<id>.draft.<formId>`), version them when format changes (`_v2`), store JSON only for small values (<~10 KB), never store secrets or large lists, remove keys on logout when user-scoped.

## Secure storage

```dart
abstract interface class TokenStore { Future<String?> access(); Future<String?> refresh(); Future<void> save({required String access, String? refresh}); Future<void> clear(); }

class SecureTokenStore implements TokenStore {
  SecureTokenStore([FlutterSecureStorage? s]) : _s = s ?? const FlutterSecureStorage(
        iOptions: IOSOptions(accessibility: KeychainAccessibility.first_unlock_this_device),
        // aOptions: AndroidOptions(...)  → options changed across majors (e.g. encryptedSharedPreferences); verify in package README
      );
  final FlutterSecureStorage _s;
  String? _a, _r; bool _loaded = false;

  Future<void> _load() async { if (_loaded) return; _a = await _s.read(key: 'access'); _r = await _s.read(key: 'refresh'); _loaded = true; }
  @override Future<String?> access() async { await _load(); return _a; }
  @override Future<String?> refresh() async { await _load(); return _r; }
  @override Future<void> save({required String access, String? refresh}) async {
    await _s.write(key: 'access', value: access);
    if (refresh != null) await _s.write(key: 'refresh', value: refresh);
    _a = access; if (refresh != null) _r = refresh; _loaded = true;
  }
  @override Future<void> clear() async { await _s.delete(key: 'access'); await _s.delete(key: 'refresh'); _a = _r = null; }
}
```
Handle `PlatformException` on read (keystore invalidated after restore/biometric change): treat as signed out, clear. Cache in memory to avoid repeated platform calls per request.
Facts to account for:
- iOS Keychain items survive app uninstall: store a `first_run_done` flag in prefs and wipe keychain tokens when it is absent.
- Android Auto Backup can restore prefs/files to another device but secure keys are not portable: exclude secure storage files and DB via `android:fullBackupContent`/`dataExtractionRules`.
- Biometric-gated entries: use `local_auth` before reading, or platform key access control options (verify package support).
- Web: secure storage is not secure (localStorage-based): avoid for tokens; use httpOnly cookies with a backend-for-frontend.

## Files and cache

| Location (`path_provider`) | Use | Backed up? |
|---|---|---|
| `getApplicationDocumentsDirectory()` | user-created documents | yes (iOS iCloud, Android) |
| `getApplicationSupportDirectory()` | app data not user-visible (DB) | iOS: backed up unless excluded |
| `getTemporaryDirectory()` | cache, OS may purge | no |
| external storage | avoid; use platform pickers/MediaStore | |
Cache policy table:
| Cache | TTL / size | Invalidate |
|---|---|---|
| API GET responses (repository tables) | stale-while-revalidate, TTL 5–60 min by data volatility | on write, on logout, on pull-to-refresh |
| Images | `cached_network_image`/`flutter_cache_manager` (verify) default 30 days, size cap 200 MB | logout for private images |
| Generated files (PDF, exports) | delete after share | on next launch |
Cleanup job at startup: delete cache entries older than TTL, cap directory size (LRU).

## Logout / account-switch purge

```dart
Future<void> purgeUserData() async {
  await ref.read(tokenStoreProvider).clear();
  await ref.read(appDatabaseProvider).purgeUser(userId);      // delete rows (transaction) or close + delete db file
  await ref.read(settingsStoreProvider).removeUserKeys(userId);
  await ref.read(fileCacheProvider).clearPrivate();
  ref.invalidate(userScopedProviders);                          // or recreate ProviderScope with a new key
  await ref.read(pushRepositoryProvider).unregisterDevice();   // server-side token
}
```
Order: stop sync/outbox worker → unregister push token → clear secure → purge DB/files → invalidate providers → navigate to login. Test that no previous user data is readable after switching accounts.

## Backup and device transfer

Android: `<application android:allowBackup="false">` or granular `dataExtractionRules`/`fullBackupContent` excluding `domain="database"`, `sharedpref` secure files; iOS: `URLResourceKey.isExcludedFromBackupKey` for DB/cache via a small method channel/plugin (verify), or keep in Caches. Decide per data class: user documents backed up, tokens never.

## Migration of preferences

On app start compare stored `prefs_version` with current; run ordered migrations (rename keys, convert formats); write new version last. Keep migrations idempotent.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Theme flashes light first | async prefs read after first frame | preload in bootstrap |
| Logged in after reinstall (iOS) | Keychain persists | first-run wipe |
| Crash reading secure storage after restore | keystore key invalidated | catch, clear, require login |
| Prefs grow unbounded | storing lists/blobs | move to DB/files |
| Data of previous user visible | user-scoped data unkeyed | namespace + purge tests |
| Tests flaky | real platform storage | inject `SettingsStore`/`TokenStore` fakes |
| Secrets in git | `.env` committed | secrets not in app at all; use backend |

## Checklist

- [ ] Typed wrappers; no direct plugin calls in features
- [ ] Tokens only in secure storage; first-run keychain wipe on iOS
- [ ] Backup rules defined and verified on both platforms
- [ ] Cache TTL/size limits and startup cleanup
- [ ] Logout purge ordered and tested
