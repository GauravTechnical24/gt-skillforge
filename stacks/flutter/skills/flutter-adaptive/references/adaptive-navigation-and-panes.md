# Adaptive navigation and pane layouts

Read when: building the app shell (bottom bar / rail / drawer), list-detail or supporting-pane screens, or wiring panes to go_router and Riverpod.
Targets: Flutter 3.50, go_router 18.x, Riverpod 3. Imports via `material_ui` (verify). Material 3 `NavigationBar`, `NavigationRail`, `NavigationDrawer` are in the framework package.

## Navigation by window class

| Class | Pattern |
|---|---|
| compact | `NavigationBar` (3–5 destinations); extras in a "More" screen or drawer |
| medium | `NavigationRail` (labels selected/all), optional FAB in `leading` |
| expanded | extended rail or `NavigationDrawer` standard (permanent) |
| large/extra-large | permanent drawer + content max width, optional supporting pane |

## AdaptiveScaffold

```dart
class AppDestination { const AppDestination(this.icon, this.selectedIcon, this.label); final IconData icon, selectedIcon; final String label; }

class AdaptiveScaffold extends StatelessWidget {
  const AdaptiveScaffold({super.key, required this.destinations, required this.selectedIndex, required this.onSelected, required this.body, this.fab});
  final List<AppDestination> destinations; final int selectedIndex; final ValueChanged<int> onSelected; final Widget body; final Widget? fab;

  @override
  Widget build(BuildContext context) {
    final wc = WindowClass.of(context);
    if (wc.isCompact) {
      return Scaffold(
        body: body, floatingActionButton: fab,
        bottomNavigationBar: NavigationBar(selectedIndex: selectedIndex, onDestinationSelected: onSelected, destinations: [
          for (final d in destinations) NavigationDestination(icon: Icon(d.icon), selectedIcon: Icon(d.selectedIcon), label: d.label),
        ]),
      );
    }
    return Scaffold(
      body: SafeArea(child: Row(children: [
        if (wc == WindowClass.medium)
          NavigationRail(selectedIndex: selectedIndex, onDestinationSelected: onSelected,
              labelType: NavigationRailLabelType.all, leading: fab,
              destinations: [for (final d in destinations) NavigationRailDestination(icon: Icon(d.icon), selectedIcon: Icon(d.selectedIcon), label: Text(d.label))])
        else
          SizedBox(width: 280, child: NavigationDrawer(selectedIndex: selectedIndex, onDestinationSelected: onSelected, children: [
            for (final d in destinations) NavigationDrawerDestination(icon: Icon(d.icon), selectedIcon: Icon(d.selectedIcon), label: Text(d.label)),
          ])),
        const VerticalDivider(width: 1),
        Expanded(child: body),
      ])),
    );
  }
}
```
Rail/drawer must not be placed under the hinge: if a vertical hinge crosses the nav area, shift (see foldables reference). With a `StatefulNavigationShell` pass `shell.currentIndex` / `shell.goBranch` (routing skill). `Scaffold.drawer` for compact secondary nav only.

## List-detail

Routes (URL is selection state):
```
/notes            → list (compact) / list + empty detail (≥ expanded)
/notes/:id        → detail (compact) / list + detail (≥ expanded)
```
```dart
class NotesPage extends ConsumerWidget {
  const NotesPage({super.key, this.selectedId});
  final String? selectedId;                      // from state.pathParameters['id']
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final wide = WindowClass.of(context).atLeast(WindowClass.expanded);
    final list = NoteList(selectedId: selectedId, onSelect: (id) => wide ? context.go('/notes/$id') : context.push('/notes/$id'));
    if (!wide) return selectedId == null ? list : NoteDetail(id: selectedId!);
    return Row(children: [
      SizedBox(width: 360, child: list),
      const VerticalDivider(width: 1),
      Expanded(child: selectedId == null ? const EmptyDetail() : NoteDetail(id: selectedId!, key: ValueKey(selectedId))),
    ]);
  }
}
```
Both `/notes` and `/notes/:id` route to `NotesPage` (the second with `selectedId`) so unfolding keeps selection and folding shows detail. Use `ref.watch(noteProvider(id))` in the detail; list keeps scroll via `PageStorageKey` or its own controller in a provider. On compact, back from detail returns to list; on wide, back leaves the section. Selected tile: `ListTile(selected:, selectedTileColor:)`.

## Supporting pane / three-pane

At ≥ large: list (320) + main (flex) + supporting pane (320–360: comments, inspector). Compact: supporting pane becomes a bottom sheet (`showModalBottomSheet`/`DraggableScrollableSheet`) or separate route. Persist pane visibility in a provider.

## Master-detail with preserved state across fold

| State | Where |
|---|---|
| selected id | URL |
| list scroll | `PageStorageKey('notes_list')` with `PageStorage` in route, or a `ScrollController` owned by a keepAlive provider |
| draft text | controller in notifier/provider, not widget |
| expanded sections | provider keyed by item id |
Keys: give panes stable `GlobalKey`/`ValueKey` so Flutter reuses elements when the layout switches between `Row` and a single widget (it will not preserve across different widget types unless keyed with `GlobalKey`).

## Dialogs and sheets on large screens

Use `showDialog` with `ConstrainedBox(maxWidth: 560)` or full-screen dialog only on compact; bottom sheets: `showModalBottomSheet(constraints: BoxConstraints(maxWidth: 640), showDragHandle: true)`, or side sheets on expanded (custom `Align(Alignment.centerRight)` panel). Menus: `MenuAnchor`.

## FAB / actions

Compact: FAB; medium: rail leading FAB; expanded: extended FAB in drawer header or toolbar buttons. Keep primary action reachable with one hand on phones (bottom).

## Predictive back and focus

On wide layouts back should close the detail selection when it is in-place (`PopScope` clearing `selectedId`) instead of leaving the screen. Provide visible focus indicators and tab order: rail → list → detail.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| List flickers/reloads on resize | pane widgets recreated without keys | stable keys, hoisted providers |
| Detail empty after unfold | selection stored in widget state | URL/provider |
| Rail overlaps content | `Expanded` missing | wrap body |
| Two scaffolds with duplicate app bars | detail has its own `Scaffold` + `AppBar` in a pane | pass `showAppBar` flag or use `Material` for embedded detail |
| Bottom bar jumps with keyboard | `resizeToAvoidBottomInset` on shell | set false on shell, true on inner forms |
| Drawer destinations differ from bar | duplicate lists | single `destinations` source |

## Checklist

- [ ] One destination list feeds bar, rail and drawer
- [ ] Selection and scroll survive resize/fold
- [ ] Compact vs wide back behavior verified
- [ ] Dialogs/sheets width-constrained on large screens
- [ ] No nested Scaffolds with duplicate app bars in panes
