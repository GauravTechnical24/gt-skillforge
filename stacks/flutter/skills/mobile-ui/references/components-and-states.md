# UI components and screen states

Read when: building screens with complete state coverage, standard components (lists, dialogs, sheets, snackbars, search), or reviewing UI quality.
Targets: Flutter 3.50, Material 3. Imports via `material_ui` (verify). Theming tokens are in the theming skill; layout adaptation in the adaptive skill.

## Screen skeleton

```dart
Scaffold(
  appBar: AppBar(title: Text(l10n.title)),
  body: SafeArea(child: RefreshIndicator.adaptive(onRefresh: refresh, child: content)),
  floatingActionButton: canAdd ? FloatingActionButton.extended(onPressed: add, icon: const Icon(Icons.add), label: Text(l10n.add)) : null,
)
```
Content always scrollable (so pull-to-refresh and small screens work): `CustomScrollView`/`ListView` with `AlwaysScrollableScrollPhysics` in empty/error states.

## State widgets

| State | Widget | Rules |
|---|---|---|
| Loading | skeleton matching layout (static boxes, optional subtle pulse) | no layout jump when data arrives; spinner only for short actions |
| Empty | icon/illustration + title + one-line help + primary action | different copy for "no data yet" vs "no results for filter" |
| Error | icon + localized message + Retry (+ secondary: contact/support) | keep app chrome; error id for support |
| Offline/stale | banner above content: "Offline — showing saved data" | non-blocking |
| Partial | inline error row at list end with retry | pagination failure |
| Success | snackbar for reversible actions with Undo; navigation for flows | no modal "OK" dialogs |
| Disabled/permission | explanation + action (settings) | never a dead button |

```dart
class AsyncBody<T> extends StatelessWidget {
  const AsyncBody({super.key, required this.value, required this.data, this.onRetry, this.isEmpty});
  final AsyncValue<T> value; final Widget Function(T) data; final VoidCallback? onRetry; final bool Function(T)? isEmpty;
  @override
  Widget build(BuildContext context) => switch (value) {
    AsyncData(:final value) when isEmpty?.call(value) ?? false => const EmptyState(),
    AsyncData(:final value) => data(value),
    AsyncError(:final error) when !value.hasValue => ErrorView(failure: Failure.from(error), onRetry: onRetry),
    AsyncError(:final value) => data(value as T),           // stale data + banner provided by caller
    _ => const SkeletonList(),
  };
}
```

## Lists

- `ListView.builder` / slivers; `ListTile` for standard rows (min height, a11y); `Dismissible` always paired with a non-gesture alternative; `ReorderableListView` with drag handles + keyboard alternatives.
- Dividers: `ListTile.divideTiles` or `SliverList.separated`; section headers as `SliverPersistentHeader`/`SliverMainAxisGroup` with pinned headers (verify availability).
- Selection mode: long-press enters selection, app bar switches to contextual actions, `Semantics(selected:)`.
- Images: `Image.network` with `cacheWidth`, `frameBuilder`/placeholder, `errorBuilder`; use a caching package for lists (verify).
- Pagination footer shows spinner or retry row.

## Dialogs, sheets, menus

| Need | Use |
|---|---|
| Confirm destructive | `showAdaptiveDialog` with specific verbs ("Delete note"/"Cancel"), destructive style; or Undo snackbar instead |
| Choose among few | `SimpleDialog`/bottom sheet list |
| Extra actions on item | `MenuAnchor`/`PopupMenuButton` (long-press on mobile) |
| Form in context | modal bottom sheet (`isScrollControlled: true`, `showDragHandle: true`), full-screen dialog on compact for long forms |
| Date/time | `showDatePicker`/`showTimePicker` |
Return values via `Navigator.pop(result)`; use `context.mounted` after awaiting; barrier dismiss disabled only when data loss risk (and `PopScope`).

## Feedback

SnackBar: one at a time (`clearSnackBars` before show), action for undo, duration 4-10 s, text from l10n; announce automatically. Banners (`MaterialBanner`) for persistent states. Haptics for confirmations (`HapticFeedback.lightImpact`) sparingly. Progress: determinate when known; never indefinite spinner >10 s without explanation/cancel.

## Search and filters

`SearchAnchor` with suggestions or `SearchBar` + results list; debounce 300 ms; keep query in state/URL; `FilterChip`/`ChoiceChip` rows (`Wrap`), clear-all action; show result count; empty-results state offers "clear filters".

## Navigation components

`NavigationBar` (3–5 destinations, labels always), `NavigationRail`, `NavigationDrawer`, `TabBar` for sibling content within a screen (`DefaultTabController`, `TabBarView` preserves state with `AutomaticKeepAliveClientMixin` when needed), `SegmentedButton` for view toggles. `BackButton` default; custom `leading` only with reason.

## Buttons and inputs

One primary (`FilledButton`) per screen region; `FilledButton.tonal`/`OutlinedButton`/`TextButton` for lesser; loading buttons keep width; icons with labels where ambiguous. Inputs per the forms skill.

## Content patterns

Cards: `Card` with `InkWell` (clipBehavior) whole-card tap, a11y merged semantics; chips for tags; `Badge` for counts (`Badge.count`); `Tooltip` on icon-only buttons; `SelectableText`/`SelectionArea` for copyable content; truncate with `maxLines` + `overflow: ellipsis` only for secondary text.

## Loading behavior details

Show skeleton only after 150–250 ms delay to avoid flashes for fast responses; keep previous content during refresh; optimistic UI for toggles; disable only the acting control, not the whole screen.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Pull-to-refresh not working on empty list | non-scrollable body | `ListView` with always-scrollable physics |
| Snackbars stack up | multiple `show` calls | `clearSnackBars()` first |
| Dialog result lost after await | context unmounted | `if (!context.mounted) return;` |
| Layout jump on load | skeleton differs from content | match dimensions |
| Tab content reloads on switch | no keep-alive | provider-held state or keep-alive mixin |
| Swipe-to-delete inaccessible | gesture only | add menu/button/custom semantics action |
| Generic "Something went wrong" everywhere | no failure mapping | map Failure types to messages/actions |

## Checklist

- [ ] All states designed: loading, empty (two kinds), error, offline/stale, success
- [ ] Gesture actions have accessible alternatives
- [ ] Dialogs/sheets adaptive and width-constrained on large screens
- [ ] Feedback via snackbar/undo, not blocking dialogs
- [ ] Strings localized; semantics verified
