# Rebuild cost, lists, images, layout

Read when: widgets rebuild too often, scrolling jank, large lists/grids, image memory, slow layout, or animation cost.
Targets: Flutter 3.50, Riverpod 3 (`select`). Sources: docs.flutter.dev/perf/best-practices, /perf/rendering (verify).

## Rebuild reduction (in order of preference)

| # | Technique | Example |
|---|---|---|
| 1 | `const` constructors and `const` child subtrees | `const SizedBox(height: 8)` |
| 2 | Push state down: smallest widget owns the `setState`/`watch` | extract `_Counter` instead of rebuilding the page |
| 3 | Narrow subscriptions | `ref.watch(userProvider.select((u) => u.name))` |
| 4 | `ValueListenableBuilder`/`AnimatedBuilder` with a `child:` param for static subtrees | the child is built once |
| 5 | Stable identity: keys on list items, no new closures capturing big objects per item | `ValueKey(item.id)` |
| 6 | Split big `build()` into widget classes, not helper methods (methods rebuild with parent) | `class _Header extends StatelessWidget` |
| 7 | `RepaintBoundary` around independently animating/painting areas, after measuring | spinner, video, chart |

Never: network, DB, sort/filter, `jsonDecode`, or `DateTime.now()` formatting in `build()`: compute in notifiers or memoise (`useMemoized`, provider `select`, cached getter). Do not create controllers/streams/futures in `build()` (a `FutureBuilder(future: api.load())` refetches every rebuild).

Find culprits: DevTools "Track widget rebuilds" (rebuild counts) or debug `debugPrintRebuildDirtyWidgets = true` (debug only, noisy).

## Lists and grids

| Do | Avoid |
|---|---|
| `ListView.builder` / `.separated`, `SliverList.builder`, `GridView.builder` | `ListView(children: [...])` for long lists, `shrinkWrap: true` inside scrollables (O(n) layout) |
| Fixed `itemExtent`/`prototypeItem` when rows are uniform | per-row `IntrinsicHeight/Width` |
| Slivers: `CustomScrollView` with `SliverAppBar`, `SliverList`, `SliverToBoxAdapter` | Column inside SingleChildScrollView with many children |
| Pagination: load next page near end (`scrollController` position, or `ListView.builder` index check) | loading all rows |
| `cacheExtent` only after measuring (default fine) | huge cacheExtent "for smoothness" |
| `AutomaticKeepAliveClientMixin` only for expensive stateful tabs | keeping every item alive |
| Item widgets `const`/cheap; heavy formatting precomputed | regex/format per frame |
| `ValueKey(id)` so reorder/insert preserve state | index keys for mutable lists |

Large datasets: virtualise with builders and keep data in a paged repository; for tables on desktop use `TwoDimensionalScrollView` packages (verify) rather than `DataTable` with thousands of rows.

## Layout cost

- `Opacity` over big subtrees → `AnimatedOpacity`/`FadeTransition` or color alpha; `ClipRRect`/`ClipPath` with `antiAlias` default is fine, `Clip.antiAliasWithSaveLayer` is expensive.
- Avoid `IntrinsicHeight`, `IntrinsicWidth`, nested `Stack` + `Positioned.fill` fanout; avoid `LayoutBuilder` rebuilding on every keyboard inset change for large trees.
- Text: avoid `Text.rich` with thousands of spans; use `SelectableText` sparingly; set `maxLines` + `overflow`.
- Shadows: `BoxShadow` with large blur on many items is raster-expensive; use `Material elevation` or pre-rendered assets.
- Sizing from `MediaQuery.sizeOf(context)` (not `MediaQuery.of`) to subscribe only to size.

## Images

| Rule | Code |
|---|---|
| Decode at display size | `Image.network(url, cacheWidth: (w * dpr).round())` or `ResizeImage(provider, width: ...)` |
| Cache | `cached_network_image` or `extended_image` (disk+memory); set `maxWidthDiskCache` (verify) |
| Formats | WebP/AVIF for photos, SVG (`flutter_svg`) for icons: avoid large SVG with filters |
| Placeholders | `frameBuilder`/`fadeInDuration`; reserve size to avoid layout shift |
| Preload | `precacheImage(provider, context)` for hero images |
| Memory cap | `PaintingBinding.instance.imageCache.maximumSizeBytes = 100 << 20` after measuring |
| Oversized | DevTools "Highlight oversized images" |
Bitmap memory = width × height × 4 bytes: a 4000×3000 photo decoded = 48 MB regardless of file size.

## Animations

- Animate only what changes: `AnimatedBuilder(child:)`, `SlideTransition`, `FadeTransition`; avoid `setState` on the page for per-frame ticks.
- Prefer `Transform`/`Opacity` transitions (compositor) to layout-affecting properties (width/height/padding) in long animations.
- Dispose controllers; use `TickerMode` to pause offstage animations; `RepaintBoundary` around the animated part.
- Lottie/Rive: keep asset size small; one active at a time; `RepaintBoundary`.

## Startup of screens

Defer heavy first build: skeleton first, data after; `WidgetsBinding.instance.addPostFrameCallback` for non-critical work; avoid synchronous `await` chains in `initState` that block the first frame (use `FutureBuilder`/provider loading state).

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Whole page rebuilds on keystroke | `watch` of a large provider in page | `select`, split widget |
| List jumps/loses state | index keys / unstable keys | `ValueKey(id)` |
| Scroll jank only first pass | image decode on UI thread / not cached | resize decode, precache |
| `shrinkWrap` list slow | measures all children | use slivers or fixed height |
| Memory spikes scrolling photos | full-res decode | `cacheWidth` |
| FutureBuilder flashes spinner repeatedly | future recreated in build | create once (provider/state) |

## Checklist

- [ ] Hot screens profiled; rebuild counts checked
- [ ] Builders, keys and `const` used; no work in `build`
- [ ] Images decoded at display size and cached
- [ ] Animations scoped, controllers disposed
