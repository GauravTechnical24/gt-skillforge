# Navigation Compose (type-safe), deep links and auth gating

Read when: maintaining a Navigation Compose app (androidx.navigation 2.8+/2.9), adding type-safe routes, nested graphs, deep links/App Links, login flows, or navigation tests (verify versions).

## Type-safe routes
```kotlin
@Serializable data object FeedRoute
@Serializable data class DetailRoute(val id: String, val tab: Int = 0)
@Serializable data object HomeGraph                 // nested graph id

@Composable
fun AppNavHost(nav: NavHostController = rememberNavController(), start: Any) {
    NavHost(nav, startDestination = start) {
        navigation<HomeGraph>(startDestination = FeedRoute) {
            composable<FeedRoute> { FeedRoute(onOpen = { nav.navigate(DetailRoute(it)) }) }
            composable<DetailRoute>(
                deepLinks = listOf(navDeepLink<DetailRoute>(basePath = "https://example.com/item")),
            ) { entry -> val args = entry.toRoute<DetailRoute>(); DetailScreen(args.id) }
        }
    }
}
```
- Supported arg types: primitives, enums, `@Serializable` types (custom `NavType` for others, e.g. `Uri`/`Instant`).
- ViewModel reads args from `SavedStateHandle.toRoute<DetailRoute>()`.
- Nested graph shared ViewModel: `hiltViewModel(nav.getBackStackEntry<HomeGraph>())`.

## Navigation actions
| Goal | Code |
|---|---|
| Top-level tab switch | `navigate(route) { popUpTo(nav.graph.findStartDestination().id) { saveState = true }; launchSingleTop = true; restoreState = true }` |
| After login, clear auth screens | `navigate(HomeGraph) { popUpTo(AuthGraph) { inclusive = true } }` |
| Result to previous | `nav.previousBackStackEntry?.savedStateHandle?.set("k", v)` and observe `getStateFlow("k", null)`; prefer shared repository state |
| Up vs Back | Up = hierarchy, Back = history; do not fake with `popBackStack` for Up |
Keep `NavController` in the app module; pass lambdas down.

## Deep links
Manifest (one Activity, `launchMode` standard unless needed):
```xml
<intent-filter android:autoVerify="true">
  <action android:name="android.intent.action.VIEW"/>
  <category android:name="android.intent.category.DEFAULT"/>
  <category android:name="android.intent.category.BROWSABLE"/>
  <data android:scheme="https" android:host="example.com" android:pathPrefix="/item"/>
</intent-filter>
```
- Host `https://example.com/.well-known/assetlinks.json` with package name + signing cert SHA-256 (include Play App Signing cert fingerprint). Verify: `adb shell pm get-app-links com.example.app`; re-verify `adb shell pm verify-app-links --re-verify com.example.app`.
- Custom schemes are hijackable: use only for non-sensitive internal flows.
- Treat params as hostile: validate IDs (`^[A-Za-z0-9_-]{1,64}$`), never navigate to arbitrary URLs from a deep link, require auth before showing private data (deep link into login then replay the destination).
- Notifications: `PendingIntent` with explicit intent + `FLAG_IMMUTABLE`; build with `NavDeepLinkBuilder`/`TaskStackBuilder` so Back goes to parent.
- Test: `adb shell am start -a android.intent.action.VIEW -d "https://example.com/item/42" com.example.app`.

## Auth gating
```kotlin
val session by authVm.session.collectAsStateWithLifecycle()   // Loading | SignedOut | SignedIn
when (session) {
    Loading -> SplashPlaceholder()
    SignedOut -> AuthNavHost()           // separate graph/host: no Back into app screens
    SignedIn -> AppNavHost(start = FeedRoute)
}
```
Switching hosts on state change drops the whole back stack: simple and safe. Remember the pending deep link in the ViewModel and replay after sign-in. Don't use `LaunchedEffect { navigate(login) }` redirects scattered across screens.

## Dialogs and bottom sheets
`dialog<ConfirmRoute> { }` destinations for back-handled/deep-linkable modals; `ModalBottomSheet` with local state otherwise. Use `AnimatedContent`-friendly enter/exit transitions on `composable(enterTransition = ...)`; predictive back requires `enableOnBackInvokedCallback` and Navigation 2.8+/Compose 1.7+ transitions.

## Testing
```kotlin
@get:Rule val rule = createComposeRule()
lateinit var nav: TestNavHostController
@Before fun setup() = rule.setContent {
    nav = TestNavHostController(LocalContext.current).apply { navigatorProvider.addNavigator(ComposeNavigator()) }
    AppNavHost(nav, start = FeedRoute)
}
@Test fun opensDetail() { rule.onNodeWithText("Item 1").performClick(); assertTrue(nav.currentBackStackEntry?.destination?.hasRoute<DetailRoute>() == true) }
```

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `IllegalArgumentException: route not found` | navigating before graph set / wrong type | navigate from event handlers, not composition |
| Deep link opens app but not screen | unverified link or wrong `basePath` | `pm get-app-links`, check `assetlinks.json` |
| Back stack wrong after notification | no synthetic parent stack | `TaskStackBuilder` / `NavDeepLinkBuilder` |
| Crash passing big arg | Binder 1 MB limit | pass ID |
| Tab state lost | missing `saveState/restoreState` | use tab navigation options above |
| Navigate called twice | double click | disable button during transition or `launchSingleTop` |

## Checklist
- [ ] All routes `@Serializable`; no string routes
- [ ] App Links verified on a release-signed build
- [ ] Deep-link params validated; auth replay works
- [ ] Back behavior tested per tab and from notifications
