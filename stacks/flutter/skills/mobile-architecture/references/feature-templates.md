# Feature skeleton templates (Riverpod 3, feature-first)

Read when: scaffolding a new feature or checking that an existing one follows the layering; copy and rename.
Targets: Flutter 3.50 / Dart 3.14, flutter_riverpod 3.x, go_router 18.x, freezed 3.x (verify with `flutter pub add`). Imports via `material_ui` (verify).

## Tree

```
lib/features/notes/
  data/
    notes_api.dart               # service: dio calls + DTOs
    note_dto.dart                # json_serializable/freezed
    notes_repository_impl.dart   # mapping, cache, Failure mapping
    notes_providers.dart         # repository + api providers (DI wiring)
  domain/
    note.dart                    # entity (immutable, no json)
    notes_repository.dart        # abstract interface class
    (use_cases/…)                # only when rules are reused/complex
  presentation/
    notes_controller.dart        # Notifier/AsyncNotifier
    notes_screen.dart            # wires providers → view
    widgets/ note_tile.dart …
  notes_routes.dart              # List<RouteBase> exported to app router
test/features/notes/             # mirrors lib/: data/, domain/, presentation/
```
Public surface of the feature: `notes_routes.dart` and (if needed) `domain/` types. Other features never import `data/` or `presentation/`.

## Domain

```dart
// domain/note.dart
@immutable
class Note {
  const Note({required this.id, required this.title, required this.updatedAt, this.done = false});
  final String id; final String title; final DateTime updatedAt; final bool done;
  Note copyWith({String? title, bool? done}) => Note(id: id, title: title ?? this.title, updatedAt: updatedAt, done: done ?? this.done);
  @override bool operator ==(Object o) => o is Note && o.id == id && o.title == title && o.updatedAt == updatedAt && o.done == done;
  @override int get hashCode => Object.hash(id, title, updatedAt, done);
}

// domain/notes_repository.dart
abstract interface class NotesRepository {
  Stream<List<Note>> watchAll();
  Future<Note> get(String id);
  Future<void> save(Note note);
  Future<void> delete(String id);
}
```
Failures thrown by repositories are the shared sealed `Failure` from `core/errors` (see error-handling reference); no Dio/Drift types cross this boundary.

## Data

```dart
// data/notes_providers.dart
@riverpod NotesApi notesApi(Ref ref) => NotesApi(ref.watch(dioProvider));
@Riverpod(keepAlive: true)
NotesRepository notesRepository(Ref ref) => NotesRepositoryImpl(api: ref.watch(notesApiProvider), dao: ref.watch(notesDaoProvider));

// data/notes_repository_impl.dart
class NotesRepositoryImpl implements NotesRepository {
  NotesRepositoryImpl({required NotesApi api, required NotesDao dao}) : _api = api, _dao = dao;
  final NotesApi _api; final NotesDao _dao;
  @override Stream<List<Note>> watchAll() => _dao.watchAll().map((rows) => rows.map((r) => r.toEntity()).toList());
  @override Future<Note> get(String id) async => (await _dao.byId(id))?.toEntity() ?? (throw const NotFoundFailure());
  @override Future<void> save(Note n) => guardCall(() async { await _dao.upsert(n.toRow(pending: true)); await _api.put(n.toDto()); await _dao.markSynced(n.id); });
  @override Future<void> delete(String id) => guardCall(() => _api.delete(id).then((_) => _dao.remove(id)));
}
```

## Presentation

```dart
// presentation/notes_controller.dart
@riverpod
class NotesController extends _$NotesController {
  @override
  Stream<List<Note>> build() => ref.watch(notesRepositoryProvider).watchAll();     // AsyncValue<List<Note>>

  Future<void> toggle(Note n) => ref.read(notesRepositoryProvider).save(n.copyWith(done: !n.done));
}

// presentation/notes_screen.dart
class NotesScreen extends ConsumerWidget {
  const NotesScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final notes = ref.watch(notesControllerProvider);
    return Scaffold(
      appBar: AppBar(title: Text(context.l10n.notesTitle)),
      body: switch (notes) {
        AsyncData(:final value) when value.isEmpty => EmptyState(message: context.l10n.notesEmpty),
        AsyncData(:final value) => NotesList(notes: value, onToggle: (n) => ref.read(notesControllerProvider.notifier).toggle(n)),
        AsyncError(:final error) => ErrorView(failure: Failure.from(error), onRetry: () => ref.invalidate(notesControllerProvider)),
        _ => const NotesSkeleton(),
      },
    );
  }
}
```
`NotesList` is a presentational widget taking plain data and callbacks (previewable, golden-testable).

## Routes

```dart
// notes_routes.dart
List<RouteBase> notesRoutes() => [
  GoRoute(path: '/notes', name: 'notes', builder: (_, __) => const NotesScreen(), routes: [
    GoRoute(path: ':id', name: 'note', builder: (_, s) => NoteDetailScreen(id: s.pathParameters['id']!)),
  ]),
];
```

## Tests to ship with the feature

| Layer | Test |
|---|---|
| Domain | equality/copyWith, use cases with fake repos |
| Data | mapper tests (DTO/row ↔ entity), repository with fake API + in-memory DB: success, failure mapping, offline |
| Presentation | controller with `ProviderContainer.test` overrides; widget test per state (loading, empty, data, error) |
| Navigation | route redirect/param test |
Use `.ai/templates/feature_test_template` style from `templates/feature_test_template.dart` in this stack if present.

## Naming

`<feature>_screen.dart`, `<feature>_controller.dart`, `<feature>_repository.dart` (interface) / `_impl`, `<feature>_api.dart`, `<entity>_dto.dart`. Provider names end in `Provider`; widgets private to a screen live in the same file or `widgets/`.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Circular imports between features | shared entity lives in one feature | move to `core/` or make a `shared_domain` package |
| Controller imports Dio | skipped repository | route through repository |
| Screen too large | logic + layout mixed | split `View` + controller |
| Tests need network | repository not overridable | provider-based DI |

## Checklist

- [ ] Interface in `domain`, impl in `data`, controller in `presentation`
- [ ] Only routes (and domain types) exported
- [ ] All four UI states implemented
- [ ] Tests mirror folders
