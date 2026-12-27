# Widget and unit testing in Flutter

Read when: writing or debugging `testWidgets`, pumping/timing problems, finders, Riverpod overrides, platform-channel stubs, text-scale/locale/size variants.
Targets: flutter_test (SDK), Flutter 3.50, mocktail. Source: docs.flutter.dev/testing, api.flutter.dev flutter_test.

## Layout and naming

```
test/
  features/<f>/{data,domain,presentation}/..._test.dart   # mirrors lib/
  helpers/{pump_app.dart,fakes.dart,fixtures/}
  goldens/ (generated PNGs)
integration_test/<journey>_test.dart
```
File ends `_test.dart`. Group by behaviour: `group('LoginForm', () { testWidgets('shows error on 401', ...) })`.

## pumpApp helper (one place for wrappers)

```dart
extension PumpApp on WidgetTester {
  Future<void> pumpApp(Widget w, {List<Override> overrides = const [], Locale locale = const Locale('en'),
      Size size = const Size(390, 844), double textScale = 1.0, ThemeMode mode = ThemeMode.light}) async {
    view.physicalSize = size * view.devicePixelRatio; // verify: use view.physicalSize on current API
    addTearDown(view.resetPhysicalSize);
    await pumpWidget(ProviderScope(overrides: overrides, child: MaterialApp(
      locale: locale, themeMode: mode, theme: lightTheme, darkTheme: darkTheme,
      builder: (c, child) => MediaQuery(data: MediaQuery.of(c).copyWith(textScaler: TextScaler.linear(textScale)), child: child!),
      localizationsDelegates: AppLocalizations.localizationsDelegates,
      supportedLocales: AppLocalizations.supportedLocales,
      home: w)));
  }
}
```
If the project migrated to `material_ui`, import from there. Prefer the project's real `MaterialApp.router` in router-dependent tests (go_router: wrap in `MaterialApp.router(routerConfig: testRouter)` with a stub route).

## Pump cheatsheet

| Call | Effect |
|---|---|
| `pump()` | one frame |
| `pump(Duration)` | advance fake clock then frame |
| `pumpAndSettle()` | pump until no frames scheduled; hangs on infinite animations (spinner, shimmer, `Stream.periodic`) → use `pump(const Duration(milliseconds: 300))` |
| `pumpWidget` | mount/replace root |
| `runAsync(() async {...})` | real async (file/isolates); fake clock otherwise |

## Finders and interaction

| Need | Code |
|---|---|
| Text / key / type | `find.text('Save')`, `find.byKey(const Key('save'))`, `find.byType(ListTile)` |
| Semantics (preferred, doubles as a11y test) | `find.bySemanticsLabel('Save')`, `tester.getSemantics(...)`, `expect(tester, meetsGuideline(textContrastGuideline))` |
| Descendants | `find.descendant(of: find.byType(Card), matching: find.text('x'))` |
| Tap/enter/drag | `await tester.tap(f); await tester.enterText(f, 'a'); await tester.drag(list, const Offset(0, -300)); await tester.fling(...)` |
| Scroll to item | `await tester.scrollUntilVisible(find.text('Z'), 200, scrollable: find.byType(Scrollable).first)` |
| Keyboard | `tester.testTextInput.receiveAction(TextInputAction.done)`, `sendKeyEvent(LogicalKeyboardKey.enter)` |
| Accessibility guidelines | `androidTapTargetGuideline`, `iOSTapTargetGuideline`, `labeledTapTargetGuideline` |

Call `await tester.ensureVisible(f)` before tapping off-screen widgets; a tap that "hits nothing" warns in the log.

## Per-state tests (screens)

For every screen provide fakes returning: loading (never-completing `Completer`), empty, error, success, offline. Assert on text/semantics, not widget internals.

```dart
testWidgets('shows retry on error', (t) async {
  final repo = FakeTodoRepo()..failWith(const NetworkFailure());
  await t.pumpApp(const TodoPage(), overrides: [todoRepoProvider.overrideWithValue(repo)]);
  await t.pump();                                   // resolve the future
  expect(find.text('Retry'), findsOneWidget);
  repo..failWith(null)..items = [todo];
  await t.tap(find.text('Retry')); await t.pump();
  expect(find.text(todo.title), findsOneWidget);
});
```
Riverpod: `ProviderContainer(overrides: [...])` for unit tests, `addTearDown(container.dispose)`; `container.listen` + `expectLater` for notifier sequences (see the state skill for details).

## Mocking and fakes

| Prefer | Because |
|---|---|
| Hand-written fake (in-memory implementation) | readable, reusable, no stubbing noise |
| `mocktail` (`class MockRepo extends Mock implements Repo {}`) | no codegen; `when(() => r.get()).thenAnswer((_) async => x)`; `registerFallbackValue(...)` for `any()` of custom types |
| `mockito` + codegen | only if the repo already uses it |
Never mock types you do not own deep (Dio internals); fake your own `ApiClient` or use `http_mock_adapter`/`MockClient` (package:http/testing.dart) at the edge. Verify interactions only when the call is the behaviour (analytics event sent).

## Platform channels and plugins

```dart
TestWidgetsFlutterBinding.ensureInitialized();
tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(const MethodChannel('app/native'), (call) async => switch (call.method) {
  'battery' => 87, _ => throw MissingPluginException() });
```
Name `setMockMethodCallHandler` on `TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger` for non-widget tests. Shared prefs: `SharedPreferences.setMockInitialValues({})` (legacy API) or use `SharedPreferencesAsync` with in-memory store (verify). Pigeon: pass the generated Host API fake.

## Time, randomness, files

`clock` package: `withClock(Clock.fixed(DateTime(2026,1,1)), () {...})`; inject `DateTime Function() now`. `fakeAsync` for timers. `Random(42)`. Temp dirs: `Directory.systemTemp.createTemp()` + `addTearDown`.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `pumpAndSettle timed out` | endless animation | `pump(duration)`; stub animation (`TickerMode`, disable shimmer in tests) |
| `A Timer is still pending` | uncancelled timer at test end | dispose widget (`pumpWidget(SizedBox())`), cancel in dispose |
| `No MediaQuery/Directionality/Theme` | pumped bare widget | use `pumpApp` |
| `HTTP request failed, 400` in tests | real `HttpClient` blocked by test binding | inject fake client |
| Finder finds nothing after navigation | animation unfinished | `pump(300ms)` then find |
| Text overflow only in test | default test font (Ahem) wide | set explicit size/fonts or avoid width asserts |
| State leaks between tests | globals/singletons | create everything in `setUp`, reset in `tearDown` |
| Test passes when it should not | missing `await` on `expectLater`/`pump` | enable `unawaited_futures` lint |

## Checklist

- [ ] One `pumpApp` helper; no ad-hoc `MaterialApp` per test
- [ ] States loading/empty/error/success covered
- [ ] No sleeps; only fake time
- [ ] Semantics/tap-target guidelines asserted for key screens
