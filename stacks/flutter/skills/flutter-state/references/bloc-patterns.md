# Bloc / Cubit patterns

Read when: the repo uses flutter_bloc, or a feature needs event-driven flows (strict ordering, audit trail, concurrency control).
Targets: flutter_bloc 9.x (9.1.4 seen 2026-12), bloc 9.x, bloc_concurrency, bloc_test, hydrated_bloc (verify versions with `flutter pub add`).

## Cubit vs Bloc

| Use | When |
|---|---|
| Cubit | simple state + methods; most screens |
| Bloc | many distinct user intents, need event transformers (debounce, restartable), event logging/replay |

## Structure

```
features/notes/presentation/bloc/
  notes_bloc.dart    // part 'notes_event.dart'; part 'notes_state.dart';
  notes_event.dart
  notes_state.dart
```

```dart
// events
sealed class NotesEvent { const NotesEvent(); }
final class NotesStarted extends NotesEvent { const NotesStarted(); }
final class NoteToggled extends NotesEvent { const NoteToggled(this.id); final String id; }
final class NotesQueryChanged extends NotesEvent { const NotesQueryChanged(this.q); final String q; }

// states: one immutable class + status enum (simple) or sealed hierarchy (strict)
enum NotesStatus { initial, loading, success, failure }
final class NotesState extends Equatable {
  const NotesState({this.status = NotesStatus.initial, this.notes = const [], this.failure});
  final NotesStatus status; final List<Note> notes; final Failure? failure;
  NotesState copyWith({NotesStatus? status, List<Note>? notes, Failure? failure}) =>
      NotesState(status: status ?? this.status, notes: notes ?? this.notes, failure: failure);
  @override List<Object?> get props => [status, notes, failure];
}

class NotesBloc extends Bloc<NotesEvent, NotesState> {
  NotesBloc(this._repo) : super(const NotesState()) {
    on<NotesStarted>(_onStarted);
    on<NoteToggled>(_onToggled, transformer: droppable());
    on<NotesQueryChanged>(_onQuery, transformer: debounceRestartable(const Duration(milliseconds: 300)));
  }
  final NoteRepository _repo;

  Future<void> _onStarted(NotesStarted e, Emitter<NotesState> emit) async {
    emit(state.copyWith(status: NotesStatus.loading));
    await emit.forEach<List<Note>>(_repo.watchAll(),            // stream → states, auto-cancelled on close
      onData: (n) => state.copyWith(status: NotesStatus.success, notes: n),
      onError: (e, _) => state.copyWith(status: NotesStatus.failure, failure: Failure.from(e)));
  }
  // ...
}

EventTransformer<E> debounceRestartable<E>(Duration d) =>
    (events, mapper) => restartable<E>().call(events.debounceTime(d), mapper);   // needs rxdart or stream_transform
```

## Transformers (bloc_concurrency)

| Transformer | Behavior | Use |
|---|---|---|
| `sequential()` | queue, default-like ordering | writes that must keep order |
| `concurrent()` | parallel | independent reads |
| `droppable()` | ignore while running | submit/tap guards |
| `restartable()` | cancel previous | search, refresh |

## Widgets

```dart
BlocProvider(
  create: (ctx) => NotesBloc(ctx.read<NoteRepository>())..add(const NotesStarted()),
  child: const NotesView(),
);

BlocBuilder<NotesBloc, NotesState>(
  buildWhen: (p, n) => p.notes != n.notes || p.status != n.status,
  builder: (context, s) => switch (s.status) { ... });

BlocListener<NotesBloc, NotesState>(
  listenWhen: (p, n) => p.failure != n.failure && n.failure != null,
  listener: (context, s) => showError(context, s.failure!));

context.select((NotesBloc b) => b.state.notes.length);    // narrow rebuild
```
- `RepositoryProvider` for repositories (constructor DI), `MultiBlocProvider` at feature root.
- Never pass `context` into a Bloc; navigate/snackbar in listeners.
- `BlocProvider.value` when reusing an existing instance across routes (do not create a second).
- Lazy creation: `BlocProvider(lazy: false)` only when you need eager events.

## Testing (bloc_test)

```dart
blocTest<NotesBloc, NotesState>(
  'emits success when repo yields',
  build: () { when(() => repo.watchAll()).thenAnswer((_) => Stream.value([note])); return NotesBloc(repo); },
  act: (b) => b.add(const NotesStarted()),
  expect: () => [const NotesState(status: NotesStatus.loading), NotesState(status: NotesStatus.success, notes: [note])],
  verify: (_) => verify(() => repo.watchAll()).called(1),
);
```
`seed:` for initial state, `wait:` for debounce, `errors:` for thrown errors. Widget tests: `MockBloc<E,S>` + `whenListen`.

## Hydrated state (persist across restarts)

`HydratedBloc`/`HydratedCubit` with `fromJson`/`toJson`; initialize `HydratedBloc.storage = await HydratedStorage.build(storageDirectory: await getApplicationDocumentsDirectory())` (or `HydratedStorageDirectory`) in bootstrap before `runApp`. Persist only UI preferences, never tokens.

## Observability

`Bloc.observer = AppBlocObserver()` overriding `onTransition`/`onError`/`onChange`; redact PII; forward `onError` to crash reporting.

## Bloc + Riverpod coexistence

Allowed during migration: expose a Bloc through a Riverpod provider (`Provider.autoDispose((ref) { final b = NotesBloc(ref.watch(repoProvider)); ref.onDispose(b.close); return b; })`) and listen with `StreamProvider`/`ref.listen(b.stream)`. Do not run both in one feature long term.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| "emit after handler completed" | `emit` after un-awaited async | `await` everything in handler; use `emit.forEach/onEach` for streams |
| State not rebuilding | mutable list, no Equatable props | immutable + `props` complete |
| Duplicate events on rebuild | `..add()` in `build` of widget | add in `create:` only |
| Bloc closed error | used after route popped | `if (isClosed) return;` for late callbacks |
| Rebuild storm | `BlocBuilder` w/o `buildWhen` on large state | `buildWhen`/`select` |

## Checklist

- [ ] Sealed events; Equatable/freezed states
- [ ] Transformer chosen per event (not default blindly)
- [ ] Repository injected, no context in Bloc
- [ ] `blocTest` for each event path including failure
- [ ] Observer wired for logging
