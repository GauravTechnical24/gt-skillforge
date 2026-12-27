# Widget patterns and build discipline

Read when: writing or reviewing widgets, fixing rebuild/jank issues, or choosing keys, slivers and lifecycle patterns.
Targets: Flutter 3.50 / Dart 3.14. Imports via `material_ui` (verify) or legacy `flutter/material.dart`.

## Widget structure

| Rule | Why |
|---|---|
| Extract widget classes, not `_buildX()` methods | classes get `const`, own element, skip rebuilds |
| `const` constructors and `const` children | identical instances skip build |
| `build()` pure: no I/O, no `Future` creation, no controller creation, no listener registration | build runs any time |
| Pass narrow data (ids, small value objects), not whole models/providers | smaller rebuild scope |
| One screen = thin `Screen` widget (wires providers) + presentational `View` (params only) | testable, previewable |
| Prefer composition over inheritance and over 20-boolean widgets | named constructors for variants |

```dart
class NoteTile extends StatelessWidget {
  const NoteTile({super.key, required this.note, required this.onTap});
  final Note note; final VoidCallback onTap;
  @override
  Widget build(BuildContext context) => ListTile(title: Text(note.title), onTap: onTap);
}
```

## StatefulWidget lifecycle

```dart
class _S extends State<W> with SingleTickerProviderStateMixin {
  late final TextEditingController _c = TextEditingController(text: widget.initial);
  late final FocusNode _f = FocusNode();
  StreamSubscription<int>? _sub;

  @override void initState() { super.initState(); _sub = stream.listen(_on); }
  @override void didUpdateWidget(W old) { super.didUpdateWidget(old); if (old.id != widget.id) _reload(); }
  @override void dispose() { _sub?.cancel(); _c.dispose(); _f.dispose(); super.dispose(); }
}
```
- `didChangeDependencies` for `InheritedWidget`/`Theme`/`MediaQuery` reads that need setup; never read `context.dependOn…` in `initState`.
- After every `await`: `if (!mounted) return;` (State) or `if (!context.mounted) return;` (any context).
- Never call `setState` in `build`, in `dispose`, or synchronously inside `initState` callbacks that run after unmount.

## Keys

| Situation | Key |
|---|---|
| List items that reorder/insert/remove | `ValueKey(item.id)` |
| Preserve state when widget moves in tree | `GlobalKey` (sparingly) |
| Force state reset when identity changes | `ValueKey(identity)` on subtree root |
| `AnimatedSwitcher` children | `ValueKey(state)` |
| Scroll position per tab | `PageStorageKey('tab-notes')` |
No keys needed for static children.

## Lists and slivers

```dart
CustomScrollView(slivers: [
  SliverAppBar.large(title: Text(title)),
  SliverList.separated(itemCount: items.length, separatorBuilder: (_, __) => const Divider(height: 1),
      itemBuilder: (_, i) => NoteTile(key: ValueKey(items[i].id), note: items[i], onTap: () => open(items[i].id))),
  const SliverToBoxAdapter(child: SizedBox(height: 80)),
])
```
- `ListView.builder`/`SliverList` for anything beyond ~20 items; never `Column` in `SingleChildScrollView` for long lists; `shrinkWrap: true` defeats laziness.
- Provide `itemExtent`/`prototypeItem` for uniform rows (cheaper layout). `SliverFillRemaining(hasScrollBody: false)` for empty states.
- Keep `ScrollController` in State/provider; dispose it.

## Rebuild control

| Tool | Use |
|---|---|
| `const` | static subtrees |
| `Consumer`/`ListenableBuilder`/`ValueListenableBuilder` | rebuild only a leaf |
| `ref.watch(p.select(...))` | field-level reactivity |
| `RepaintBoundary` | independently repainting regions (animations) |
| `AnimatedBuilder(child:)` | static child |
| `Builder` | get a lower `BuildContext` (e.g. `Scaffold.of`) |
Find hot spots with DevTools "Track widget builds" and the rebuild stats; do not guess.

## Context and inherited data

- Use specific accessors: `Theme.of`, `MediaQuery.sizeOf`, `Directionality.of`, `Localizations.of`. Avoid `MediaQuery.of(context)` (rebuilds on any change).
- Do not store `BuildContext` in fields or pass across async gaps without `mounted` checks; `ScaffoldMessenger.of(context)` captured before `await` is safe to use after.
- Custom inherited data: `InheritedWidget` + `updateShouldNotify`, or just a provider.

## Platform and adaptive widgets

`Switch.adaptive`, `showAdaptiveDialog`, `CircularProgressIndicator.adaptive`, `Theme.of(context).platform` for behavior; `ScrollConfiguration` for physics. Keep separate widgets per platform only when UX demands.

## Error and loading UI

Wrap risky subtrees: `ErrorWidget.builder` custom in release (friendly fallback, no stack trace), `FlutterError.onError` + `PlatformDispatcher.instance.onError` to crash reporting. Loading: skeleton matching final layout (avoids layout shift), not a lone centered spinner for list screens.

## Dart 3 usage in widgets

```dart
Widget build(BuildContext context) => switch (state) {
  Loading() => const Skeleton(),
  Failure(:final error) => ErrorView(error: error),
  Loaded(:final items) when items.isEmpty => const EmptyView(),
  Loaded(:final items) => ItemList(items: items),
};
```
Sealed state + exhaustive switch; records for `(int, String)` returns; if-case for nullable unwrapping: `if (user case final u?) ...`.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| State resets when list reorders | no/incorrect keys | `ValueKey(id)` |
| "setState() called after dispose" | async callback | `mounted` check, cancel subscriptions |
| Controller text jumps | recreated in `build` | State-owned controller |
| Everything rebuilds on keyboard open | `MediaQuery.of` | `viewInsetsOf` |
| RenderFlex overflow | unconstrained Row/Column children | `Flexible`/`Expanded`/`Wrap` |
| Unbounded height error | ListView inside Column | `Expanded` or slivers |
| Jank in long list | heavy `build`, big images | `const`, `cacheWidth`, builder constructors |
| Hot reload does not apply | state in `static final`/`main` | move into widgets/providers |

## Checklist

- [ ] No helper-method widgets; `const` where possible
- [ ] Controllers/focus nodes/subscriptions disposed
- [ ] `mounted`/`context.mounted` after each await
- [ ] Stable keys on dynamic lists
- [ ] Narrow `watch`/`select`; no work in `build`
