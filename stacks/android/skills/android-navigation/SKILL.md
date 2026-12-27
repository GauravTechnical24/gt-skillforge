---
name: android-navigation
description: Use for Android Compose navigation: Navigation 3 back stacks, type-safe Navigation Compose routes, deep links, nested graphs, adaptive scenes, results, auth gating, predictive back.
---

# Android navigation (Compose)

Choose first:

| Situation | Use |
|---|---|
| New app, Compose-only | **Navigation 3** (`androidx.navigation3`): you own the back stack as a `SnapshotStateList` |
| Existing app on Navigation Compose | stay; migrate to type-safe `@Serializable` routes first |
| Fragments/XML screens present | Navigation component + Safe Args until migrated |

## Quick rules
- Routes are `@Serializable` types (objects for no-arg, data classes for args). No string route concatenation.
- Pass IDs, not objects: load the entity in the destination's ViewModel. Never pass large or sensitive data in args.
- Navigation state is state: back stack persisted with `rememberNavBackStack` (Nav3) so it survives process death; keep it in one place (app-level), not in feature composables.
- Features expose callbacks (`onOpenDetail: (Id) -> Unit`); only the app module touches `NavController`/back stack.
- ViewModels scope to the entry/destination, not the Activity (Hilt: `hiltViewModel()`).
- Top-level destinations: bottom bar/rail with `NavigationSuiteScaffold`; each top-level keeps its own back stack (save/restore state); tapping the selected tab pops to its root.
- Deep links: declare in the manifest intent filters + verified App Links (`autoVerify`, `assetlinks.json`); treat every deep link argument as untrusted input and validate.
- Auth gating: derive the start destination from session state; replace the stack on login/logout (clear back stack); never leave a signed-out screen reachable via Back.
- Results between screens: shared ViewModel/repository state or a result channel scoped to the caller; avoid callbacks stored in objects.
- Predictive back: `android:enableOnBackInvokedCallback="true"`; use `BackHandler`/`PredictiveBackHandler` only for real interception; animations come from the scene strategy/transitions.
- Dialogs/bottom sheets as destinations when they need deep links or back handling; otherwise local state.
- Test with `TestNavHostController` (Navigation Compose) or by asserting the back stack list (Nav3).

## References
| File | Read when |
|---|---|
| `references/navigation3.md` | building or migrating to Navigation 3: entries, decorators, scenes, multi-back-stack |
| `references/navigation-compose-deeplinks.md` | type-safe Navigation Compose, nested graphs, deep links, App Links, auth gating, testing |
