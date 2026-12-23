---
name: android-architecture
description: Use for Android app structure: ViewModel, Kotlin coroutines/Flow, Hilt, Room, DataStore, WorkManager, navigation, offline-first repositories.
---

# Android architecture (Kotlin)

Layers: UI (Compose) → ViewModel (UI state, events) → repository (single source of truth) → data sources (Room, network, DataStore). Add a domain/use-case layer only when logic is reused or complex.

- **Coroutines/Flow:** `viewModelScope`; expose `StateFlow<UiState>` (`stateIn(WhileSubscribed(5_000))`); one-off events as state consumed by UI, not `SharedFlow` side-channels. Inject dispatchers; never `GlobalScope`; rethrow `CancellationException`.
- **DI:** Hilt (or Koin if the project uses it); constructor injection; scopes match lifetime.
- **Room:** DAOs return `Flow`; explicit migrations (never `fallbackToDestructiveMigration` in production); export schemas; transactions for multi-table writes; indexes for query columns.
- **DataStore** for settings (not SharedPreferences for new code); secrets in Android Keystore/EncryptedFile-style APIs, never plain storage.
- **Networking:** Retrofit/Ktor or the project's client; typed errors mapped in the repository; timeouts; no main-thread I/O.
- **Background:** WorkManager with constraints for deferrable work; foreground services need a declared type; respect Doze and app-standby.
- **Navigation:** type-safe routes; state survives configuration change and process death (`SavedStateHandle`).
- **Offline-first:** local DB is the truth; writes queued and retried idempotently; show pending/stale state.
- **Tests:** JUnit + MockK/Turbine for ViewModels and repositories with fake data sources; Room in-memory DB tests.

Verify current library versions at developer.android.com/jetpack/androidx/versions before pinning. For offline-first sync and secure storage see the official Android guidance; for sync and security detail.
