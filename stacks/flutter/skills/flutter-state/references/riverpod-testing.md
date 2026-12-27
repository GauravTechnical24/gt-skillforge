# Testing Riverpod code

Read when: writing unit/widget/integration tests for notifiers, overriding repositories, asserting provider transitions, or testing apps that use go_router.
Targets: flutter_riverpod 3.x, flutter_test, mocktail (verify versions via `flutter pub add dev:mocktail`).

## Rules

| Rule | Why |
|---|---|
| Override at the repository/client provider, not deep internals | tests stay valid across refactors |
| Prefer hand-written fakes for repositories; mocktail for one-off interactions | fakes keep behavior realistic |
| One `ProviderContainer.test` per test | auto-disposed; no shared state |
| Keep listeners open when testing auto-dispose providers | otherwise provider disposes between reads |
| Use `fakeAsync`/`pump` for debounce/retry timing | no real sleeps |
| Disable auto-retry in tests | retries hide failures and slow tests (`retry: (_, __) => null`) |

## Unit: notifier

```dart
class FakeNoteRepo implements NoteRepository {
  final items = <Note>[Note(id: '1', title: 'a')];
  Object? failNext;
  @override
  Future<List<Note>> fetchAll() async {
    if (failNext case final e?) { failNext = null; throw e; }
    return List.of(items);
  }
  // ...other methods
}

ProviderContainer makeContainer(FakeNoteRepo repo) => ProviderContainer.test(
      overrides: [noteRepoProvider.overrideWithValue(repo)],
      retry: (_, __) => null,                       // verify named arg on installed version
    );

test('loads notes', () async {
  final c = makeContainer(FakeNoteRepo());
  final sub = c.listen(notesProvider, (_, __) {});  // keep alive
  expect(sub.read(), isA<AsyncLoading>());
  await c.read(notesProvider.future);
  expect(sub.read().value, hasLength(1));
});

test('rollback on failure', () async {
  final repo = FakeNoteRepo();
  final c = makeContainer(repo);
  await c.read(notesProvider.future);
  repo.failNext = Exception('x');
  await c.read(notesProvider.notifier).toggle('1');
  expect(c.read(notesProvider).value!.first.done, isFalse);
});
```
`ProviderContainer.test` disposes on test teardown. If it is missing in your version, use `final c = ProviderContainer(overrides: [...]); addTearDown(c.dispose);`.

## Assert a sequence of states

```dart
final states = <AsyncValue<List<Note>>>[];
c.listen(notesProvider, (_, n) => states.add(n), fireImmediately: true);
await c.read(notesProvider.notifier).refresh();
expect(states.map((s) => s.runtimeType), [AsyncLoading<List<Note>>, AsyncData<List<Note>>, ...]);
```
Or use a mocktail `Listener` class (`class Listener<T> extends Mock { void call(T? p, T n); }`) and `verifyInOrder`.

## Override recipes

| Target | Override |
|---|---|
| Plain `Provider`/repo | `p.overrideWithValue(fake)` |
| `Notifier`/`AsyncNotifier` | `p.overrideWith(() => FakeNotifier())` (class extends the real notifier or implements build) |
| `FutureProvider`/`StreamProvider` | `p.overrideWith((ref) => Future.value(x))` / `Stream.value(x)` |
| Family | `p(arg).overrideWith(...)` or override whole family |
| Clock/ID generator | provide `clockProvider`, `idGeneratorProvider` from `core/` |
| Platform services (connectivity, prefs) | provider wrapping interface; override with fake |

```dart
class FakeAuth extends Auth {                       // Auth is the real AsyncNotifier
  @override
  Future<Session?> build() async => const Session(userId: 'u1');
}
// overrides: [authProvider.overrideWith(FakeAuth.new)]
```

## Widget test

```dart
Future<void> pumpApp(WidgetTester tester, Widget child, {List<Override> overrides = const []}) =>
    tester.pumpWidget(ProviderScope(
      overrides: overrides,
      retry: (_, __) => null,
      child: MaterialApp(home: child),            // add localization delegates if screen uses l10n
    ));

testWidgets('shows error and retries', (tester) async {
  final repo = FakeNoteRepo()..failNext = Exception('boom');
  await pumpApp(tester, const NotesScreen(), overrides: [noteRepoProvider.overrideWithValue(repo)]);
  await tester.pumpAndSettle();
  expect(find.text('Retry'), findsOneWidget);
  await tester.tap(find.text('Retry'));
  await tester.pumpAndSettle();
  expect(find.byType(NoteTile), findsOneWidget);
});
```
Do not `pumpAndSettle` with infinite animations (spinners): use `pump(Duration)`.

## With go_router

Provide `routerProvider` override with a `GoRouter` built from test routes (`initialLocation`), or wrap the screen in `MaterialApp.router` using a minimal router. Verify navigation via a `MockGoRouter` (mocktail `Mock implements GoRouter`) wrapped in `InheritedGoRouter(goRouter: mock, child: ...)`.

## Provider observer in tests

Attach a recording observer to find unexpected rebuilds: `ProviderContainer.test(observers: [rec])` then assert `rec.updates.where((u) => u.provider == p).length`.

## Integration tests

Use `integration_test` with the real provider graph but override the base URL/client to a local fake server (e.g. `shelf` in-process) or a seeded staging backend. Reset state between tests by re-pumping a fresh `ProviderScope(key: UniqueKey())`.

## Golden tests with providers

Override async providers with `AsyncData` fixtures (`overrideWithValue` on `FutureProvider` is not available in some versions; use `overrideWith((ref) => value)`); load fonts; set `tester.view.physicalSize` and `devicePixelRatio`; reset in `addTearDown(tester.view.reset)`.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Test hangs on `.future` | auto-dispose provider disposed, or retry loop on failure | `listen` first; disable retry |
| "A Timer is still pending" | retry/debounce timers | `retry: null`; `fakeAsync` + `flushMicrotasks` / `elapse` |
| Override ignored | provider read through a different `ProviderScope` (dialog/route overlay using root navigator is fine; nested scopes are not) | override at the scope that owns the provider |
| Mock returns null for async | missing `when(...).thenAnswer((_) async => x)` | register fallback values; use fakes |
| State leaks between tests | global `ProviderContainer` | create per test |

## Checklist

- [ ] Fakes for repositories live in `test/fakes/`
- [ ] Retry disabled in tests
- [ ] Success, empty, error, retry, and disposal paths covered
- [ ] No real network/disk/time
- [ ] Widget tests assert semantics (labels) not only text
