# Compose theming, edge-to-edge, accessibility and i18n

Read when: setting up Material 3 theme, dynamic color, edge-to-edge insets, TalkBack/font-scale support, localization, RTL. Targets Material 3 1.5, Compose 1.12 (verify).

## Theme setup
```kotlin
@Composable
fun AppTheme(dark: Boolean = isSystemInDarkTheme(), dynamic: Boolean = true, content: @Composable () -> Unit) {
    val ctx = LocalContext.current
    val scheme = when {
        dynamic && Build.VERSION.SDK_INT >= 31 -> if (dark) dynamicDarkColorScheme(ctx) else dynamicLightColorScheme(ctx)
        dark -> DarkColors else -> LightColors
    }
    MaterialTheme(colorScheme = scheme, typography = AppTypography, shapes = AppShapes, content = content)
}
```
- Generate schemes with Material Theme Builder; keep brand colors as custom roles in a `CompositionLocal` (`LocalExtraColors`), not hard-coded in screens.
- Typography in `sp`, spacing in a `Spacing` object via CompositionLocal; no magic numbers in screens.
- Use `MaterialTheme.colorScheme.onSurface` etc.; ensure contrast >= 4.5:1 text, 3:1 UI components.
- Shape/motion tokens: `MaterialTheme.shapes`, `MaterialTheme.motionScheme` (M3 Expressive; verify availability in your version).

## Edge-to-edge (default on targetSdk 35+)
```kotlin
class MainActivity : ComponentActivity() {
  override fun onCreate(s: Bundle?) { enableEdgeToEdge(); super.onCreate(s); setContent { AppTheme { App() } } }
}
```
- Use `Scaffold` (supplies `innerPadding`); apply `Modifier.padding(innerPadding)` or `contentPadding` on lazy lists so content scrolls under bars.
- Keyboard: `Modifier.imePadding()` on the container above the field; `android:windowSoftInputMode="adjustResize"`.
- Custom insets: `WindowInsets.safeDrawing`, `.navigationBars`, `.displayCutout`; consume once (`consumeWindowInsets`) to avoid double padding.
- Dialogs/bottom sheets: M3 components handle insets; custom windows need `decorFitsSystemWindows=false`.

## Accessibility
| Item | Do |
|---|---|
| Images/icons | `contentDescription` meaningful, `null` for decorative |
| Clickable rows | `Modifier.clickable(onClickLabel=...)`, merge children: `Modifier.semantics(mergeDescendants = true) {}` |
| Custom controls | `Modifier.semantics { role = Role.Switch; stateDescription = "On" }`, `toggleable`/`selectable` |
| Touch target | >= 48dp (`minimumInteractiveComponentSize()`) |
| Headings | `Modifier.semantics { heading() }` |
| Live updates | `liveRegion = LiveRegionMode.Polite` |
| Custom actions | `customActions = listOf(CustomAccessibilityAction("Archive") { ...; true })` |
| Error text | `error("msg")` semantics on text fields |
| Traversal | `traversalIndex`, `isTraversalGroup` only when default order is wrong |
| Font scale | test 200%: no fixed `height` on text containers, use `heightIn(min=)`; `sp` for text |
| Color only | never use color alone for state; add icon/text |
| Motion | check `Settings.Global.ANIMATOR_DURATION_SCALE` == 0 or reduced motion: skip decorative animation |

Test: `composeTestRule.onNodeWithContentDescription(...)`, Accessibility Test Framework via `enableAccessibilityChecks()` in compose tests (verify), Accessibility Scanner, manual TalkBack pass and Switch Access.

## Localization
- All strings in `res/values/strings.xml`; `stringResource(R.string.x, arg)`; `pluralStringResource(R.plurals.n, count, count)`; positional args `%1$s`.
- Per-app language: `res/xml/locales_config.xml` + `android:localeConfig`; set at runtime with `AppCompatDelegate.setApplicationLocales(LocaleListCompat.forLanguageTags("de"))` (AppCompat) / `LocaleManager` (API 33+).
- Formatting via `java.text`/`java.time` with `Locale`, `NumberFormat.getCurrencyInstance()`; never concatenate strings or format manually.
- RTL: `start/end` not `left/right`; mirror directional icons (`Icons.AutoMirrored`); test pseudolocales (`en-XA`, `ar-XB`) enabled with `pseudoLocalesEnabled = true` in debug build type.
- Don't translate in code; use Android Studio translations editor or XLIFF/Crowdin export.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Content hidden behind nav bar | edge-to-edge insets ignored | Scaffold padding / `safeDrawing` |
| Double top padding | insets applied by Scaffold and child | `consumeWindowInsets` |
| TalkBack reads each cell of a row | no merge | `mergeDescendants = true` |
| Text clipped at large font | fixed height | `heightIn(min)`, test 200% |
| Dynamic color looks off-brand | brand tokens bypassed | keep brand accents as extra roles; allow user toggle |
| Wrong plural in some language | string concatenation | `plurals` resources |

## Checklist
- [ ] Light/dark/dynamic previews; contrast checked
- [ ] Insets handled once; IME tested
- [ ] TalkBack pass on main journey; 200% font; RTL pseudolocale
- [ ] Strings external; plurals via resources
