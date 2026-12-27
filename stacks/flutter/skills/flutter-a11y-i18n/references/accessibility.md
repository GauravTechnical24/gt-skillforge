# Flutter accessibility in depth

Read when: making custom widgets accessible, debugging TalkBack/VoiceOver output, handling text scale/contrast/motion, writing a11y tests, or auditing a release.
Targets: Flutter 3.50, flutter_test guidelines, WCAG 2.2 AA, Android TalkBack, iOS VoiceOver. Mark `(verify)` APIs if analyzer complains.

## Semantics recipes

| Case | Code |
|---|---|
| Custom tappable | `Semantics(button: true, label: 'Add to favorites', onTap: onTap, child: GestureDetector(onTap: onTap, child: icon))` or build from `InkWell` + `Semantics`; best: `IconButton(tooltip: ...)` |
| Toggle | `Semantics(toggled: isOn, label: ..., child: ...)` or `Switch` with `SwitchListTile(title:)` |
| Selected tab/item | `Semantics(selected: true, inMutuallyExclusiveGroup: true, ...)` |
| Heading | `Semantics(header: true, child: Text(...))` |
| Image meaningful | `Image(..., semanticLabel: 'Profile photo of Ana')` |
| Image decorative | `Image(..., excludeFromSemantics: true)` |
| Combine row into one stop | `MergeSemantics(child: Row(...))` |
| Hide duplicate | `ExcludeSemantics(child: ...)` |
| Custom action | `Semantics(customSemanticsActions: {const CustomSemanticsAction(label: 'Delete'): onDelete}, ...)` replaces swipe-only gestures |
| Value/progress | `Semantics(value: '45 percent', child: ...)` / `LinearProgressIndicator(semanticsLabel:, semanticsValue:)` |
| Live region | `Semantics(liveRegion: true, child: Text(status))` |
| Read order | `Semantics(sortKey: const OrdinalSortKey(1), ...)` within `Semantics(container: true)` groups |
| Hint | `Semantics(hint: 'Double tap to open details')` (do not repeat label) |
Do not add `Semantics(label:)` over widgets that already expose text (it replaces/duplicates). Use `semanticsLabel` on `Text` only for pronunciation (e.g. "A.I." → "A I").

Swipe-to-delete, long-press menus and drag handles must have an alternative: visible button, menu, or custom semantics action.

## Announcements

Prefer live regions for persistent areas. For one-off messages (e.g. "Saved") use the announcement API: in recent Flutter `SemanticsService.sendAnnouncement(View.of(context), message, Directionality.of(context))` (verify; older `SemanticsService.announce`). SnackBars are announced by default; custom toasts are not.

## Focus

- `autofocus` only where expected (dialog primary field). After navigation, screen readers focus the new route's first semantics node; make the first node the screen title (`AppBar` title as header).
- Focus management: `FocusScope`, `FocusNode.requestFocus()` on error; return focus to the invoking element after dialogs close (default for routes).
- Keyboard/switch access: all actions reachable with Tab/arrow; test with a hardware keyboard. `FocusableActionDetector` for custom controls with `onShowFocusHighlight`.
- Dialogs trap focus automatically (modal routes).

## Text scale and display settings

```dart
final scaler = MediaQuery.textScalerOf(context);          // TextScaler (nonlinear on Android 14+)
final bold = MediaQuery.boldTextOf(context);
final reduceMotion = MediaQuery.disableAnimationsOf(context);
final highContrast = MediaQuery.highContrastOf(context);
```
- Use `Text` with theme styles; avoid `Text` inside fixed `SizedBox(height:)`. Use `Flexible`, `Wrap`, `minHeight`.
- Scale non-text sizes tied to text with `scaler.scale(16)` (icons next to text).
- Don't use `maxLines: 1` + `ellipsis` for critical info (prices, errors, buttons); allow wrap.
- Clamp only as last resort and ≥2.0: `MediaQuery.withClampedTextScaling(maxScaleFactor: 2.0, child: ...)`.
- Reduce motion: skip parallax/auto-carousels; replace large transitions with fades; `Duration.zero` where `reduceMotion`.

## Targets and spacing

`kMinInteractiveDimension` = 48. `IconButton` meets it by default; `InkWell` around small icon does not. Wrap: `ConstrainedBox(constraints: BoxConstraints(minWidth: 48, minHeight: 48))`. Keep ≥8dp between targets. `materialTapTargetSize: MaterialTapTargetSize.padded` (default on mobile; do not set `shrinkWrap` for touch UIs).

## Color and contrast

Use theme roles (`onSurface` on `surface`) that are designed to pass. For custom colors compute contrast: ratio = (L1+0.05)/(L2+0.05) using `Color.computeLuminance()`; test in unit tests for brand pairs. Error/success: icon + text, not color only. Disabled states can be low contrast but keep text legible. Support high contrast/dark. Charts: pattern/labels plus color.

## Media

Captions/transcripts for video/audio; do not autoplay with sound; provide pause/stop for animations (Lottie/Rive loops), alt text for illustrations that carry meaning. Haptics are not a substitute for feedback.

## Automated tests

```dart
testWidgets('home meets a11y guidelines', (tester) async {
  final handle = tester.ensureSemantics();
  await pumpApp(tester, const HomeScreen());
  await expectLater(tester, meetsGuideline(androidTapTargetGuideline));
  await expectLater(tester, meetsGuideline(iOSTapTargetGuideline));
  await expectLater(tester, meetsGuideline(labeledTapTargetGuideline));
  await expectLater(tester, meetsGuideline(textContrastGuideline));
  handle.dispose();
});

testWidgets('2x text scale has no overflow', (tester) async {
  tester.platformDispatcher.textScaleFactorTestValue = 2.0;     // or MediaQuery override (verify)
  addTearDown(tester.platformDispatcher.clearAllTestValues);
  await pumpApp(tester, const HomeScreen());
  expect(tester.takeException(), isNull);
});

expect(tester.getSemantics(find.byType(FavoriteButton)), matchesSemantics(label: 'Add to favorites', isButton: true, hasTapAction: true, isEnabled: true, hasEnabledState: true, isFocusable: true));
```
Debug: `MaterialApp(showSemanticsDebugger: true)`, DevTools Inspector semantics tree, `debugDumpSemanticsTree()`.

## Manual pass (each release, key flows)

1. TalkBack (Android): swipe through every screen; every control announces role + name + state; no unlabeled "button"; order logical; custom actions available.
2. VoiceOver (iOS): same; rotor headings work; no focus traps.
3. Font size max + display size max; bold text; reduce motion; high contrast; dark.
4. External keyboard / Switch Access: reach and activate everything.
5. Screen reader with forms: label, hint, error announced; success announced.
Record issues with severity; block release on P0 (unlabeled primary actions, keyboard traps, unusable at 200%).

## Platform notes

- Android: `android:importantForAccessibility` is managed by Flutter; do not override in host. Check Accessibility Scanner (Google) for targets/contrast.
- iOS: Accessibility Inspector in Xcode; `Semantics(identifier:)` for UI tests (not read to users).
- Web: Flutter web semantics are off until enabled (`SemanticsBinding.instance.ensureSemantics()` or placeholder activation); required for screen readers/SEO-lite (verify).

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Screen reader reads "button" only | icon-only without label/tooltip | `tooltip`/`Semantics.label` |
| Reads twice | label on parent + child text | `ExcludeSemantics`/`MergeSemantics` |
| Item not reachable | gesture-only | add semantic action or button |
| Error message silent | color-only/`Text` outside live region | `errorText`, live region, announcement |
| Truncated at 200% | fixed height | flexible layout |
| Focus jumps on rebuild | new `Key`/node each build | stable keys, nodes in State |
| Tests pass but TalkBack poor | tests do not check order/meaning | manual pass |

## Checklist

- [ ] Labels, roles, states for all custom controls; swipe actions have alternatives
- [ ] Targets ≥48dp; contrast verified; no color-only meaning
- [ ] 200% text, bold, high contrast, reduce motion verified
- [ ] Guideline tests in CI for key screens
- [ ] TalkBack + VoiceOver pass recorded for release
