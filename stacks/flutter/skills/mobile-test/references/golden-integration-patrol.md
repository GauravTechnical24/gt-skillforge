# Golden, integration and Patrol tests

Read when: adding golden (screenshot) tests, `integration_test` journeys, native-dialog tests with Patrol, device farms, or flaky E2E.
Targets: Flutter 3.50, `integration_test` (SDK), `patrol` (verify version and CLI), `alchemist` (verify). Sources: docs.flutter.dev/testing/integration-tests, patrol.leancode.co.

## When to use which

| Layer | Tool | Runs on | Cost | Use for |
|---|---|---|---|---|
| Widget | `testWidgets` | VM, no device | ms | logic of one screen |
| Golden | `matchesGoldenFile` / alchemist | VM | ms | design-system parts, themes, locales |
| Integration | `integration_test` | device/emulator | s-min | critical journeys inside Flutter UI |
| Native E2E | Patrol | device/emulator | min | permissions dialogs, notifications, WebView/OS settings, deep links from outside, app restart |
| Manual | checklist | real device | human | hardware, store-specific |

Keep the pyramid: many widget, some golden, few E2E (login, purchase, sync, onboarding).

## Goldens

```dart
testWidgets('PrimaryButton goldens', (t) async {
  for (final mode in ThemeMode.values.where((m) => m != ThemeMode.system)) {
    await t.pumpApp(const Center(child: PrimaryButton(label: 'Pay')), mode: mode);
    await expectLater(find.byType(PrimaryButton), matchesGoldenFile('goldens/primary_button_${mode.name}.png'));
  }
}, tags: ['golden']);
```
- Update: `flutter test --update-goldens --tags golden` then review the PNG diff in the PR.
- Platform drift: fonts/antialiasing differ per OS. Generate and compare on the same OS (CI Linux image) or use a golden library that renders with a deterministic font (alchemist: CI-style goldens use Ahem blocks; verify). Do not let developers commit macOS-generated goldens when CI is Linux.
- Load real fonts if you want readable goldens (`FontLoader`), accept the platform pinning.
- Scope: components and states (disabled, error, long text, 200% text, RTL), not whole screens with live data.
- Failures write `test/failures/*_diff.png`: gitignore them; upload as CI artifact.
- Tag in `dart_test.yaml`: `tags: { golden: {} }`; run `flutter test --exclude-tags golden` locally when needed.

## integration_test

```
integration_test/app_test.dart
```
```dart
void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();
  testWidgets('login → home', (t) async {
    await app.main(); await t.pumpAndSettle();
    await t.enterText(find.byKey(const Key('email')), 'qa@example.com');
    await t.enterText(find.byKey(const Key('password')), const String.fromEnvironment('QA_PASSWORD'));
    await t.tap(find.byKey(const Key('login'))); await t.pumpAndSettle();
    expect(find.text('Home'), findsOneWidget);
  });
}
```
Run: `flutter test integration_test --dart-define-from-file=env/staging.json -d <device>`. Rules: test against a staging backend or a fake server started on the host (`10.0.2.2` is the Android emulator's host alias); seed data per test; independent tests; stable `Key`s or semantics labels; no real payments/emails; screenshots via `binding.takeScreenshot` (Android needs `convertFlutterSurfaceToImage()`; verify).

Performance traces: `binding.traceAction(() async {...}, reportKey: 'scroll')` and `TimelineSummary` in a driver script for scroll/frame metrics on a real device (profile mode).

## Patrol (native automation)

```yaml
# pubspec.yaml
dev_dependencies:
  patrol: any   # replace via `flutter pub add --dev patrol`
patrol:
  app_name: My App
  flavor: staging
  android: { package_name: com.example.app }
  ios: { bundle_id: com.example.app }
```
```dart
patrolTest('allows notifications and opens deep link', ($) async {
  await $.pumpWidgetAndSettle(const App());
  await $(#enableNotifications).tap();
  await $.platform.mobile.grantPermissionWhenInContext();   // Patrol 4 API; older: $.native.grantPermissionWhenInContext() (verify)
  await $.platform.mobile.pressHome();
  await $.platform.mobile.openUrl('myapp://orders/42');      // verify exact method
  await $(#orderTitle).waitUntilVisible();
});
```
Commands: `dart pub global activate patrol_cli`, `patrol doctor`, `patrol test -t integration_test/x_test.dart --flavor staging`, `patrol build android|ios` (for device farms). Requires native setup steps (Android `MainActivityTest`, iOS `RunnerUITests` target): follow the current setup page (verify).

## CI and device farms

| Option | Notes |
|---|---|
| GitHub Actions + `reactivecircus/android-emulator-runner` | Linux KVM, API 34-36 images; cache AVD |
| macOS runner + iOS simulator | `xcrun simctl`, boot before test |
| Firebase Test Lab | upload APK + test APK (`flutter build apk --debug` + `./gradlew app:assembleAndroidTest`) or Patrol builds; matrix of devices |
| BrowserStack/AWS Device Farm | supported by Patrol builds (verify) |
Retries: at most one automatic retry for infra failures; record flaky tests and fix; never mask with loops.

## Flake triage

| Symptom | Cause | Fix |
|---|---|---|
| Passes locally, fails CI | animation/timing, slower emulator | wait on conditions (`waitUntilVisible`), not sleeps |
| `pumpAndSettle` hang on device | infinite animation | `pump(duration)` loop with condition |
| Permission dialog blocks | native UI | Patrol, or pre-grant: `adb shell pm grant <pkg> <perm>` |
| State from previous test | app not reset | `adb shell pm clear`, or clear storage in `setUp` |
| Golden diffs on CI only | platform font differences | generate on CI image |

## Checklist

- [ ] Goldens generated on the CI OS, reviewed in PRs
- [ ] E2E covers money/auth/sync journeys only, with seeded staging data
- [ ] Secrets from `--dart-define`/CI secrets, not committed
- [ ] Failure artifacts (screenshots, logs, diffs) uploaded
