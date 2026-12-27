# Layout: grid, flexbox, container queries, fluid sizing
Read when: building page/component layouts, converting media queries to container queries, subgrid, fluid type/spacing, or sticky/scroll layouts.
Targets: Baseline: grid, subgrid, container size queries, `dvh`, `clamp()`. Container style queries and `scroll-state()` queries: verify support.

## Choosing a layout tool
| Situation | Use |
|---|---|
| One axis, content-sized items, nav bars, button rows | Flexbox (`gap`, `flex-wrap`) |
| Two axes, page frame, card grids | Grid |
| Cards with aligned inner rows (title/body/footer) | Grid + `subgrid` |
| Auto-fit card grid | `grid-template-columns: repeat(auto-fill, minmax(min(100%, 16rem), 1fr))` |
| Component reacts to its own width | Container query |
| Whole page chrome changes | Media query |
| Center anything | `display:grid; place-items:center` |
| Equal height columns | Grid (default stretch) |

## Page frame
```css
.app {
  display: grid;
  min-block-size: 100dvh;
  grid-template: "head head" auto "side main" 1fr "foot foot" auto / minmax(14rem, 18rem) minmax(0, 1fr);
}
@media (width < 48rem) { .app { grid-template: "head" "main" "foot" / minmax(0, 1fr) } .side { display: none } }
```
Use `minmax(0, 1fr)` to stop long content blowing out the track; `min-inline-size: 0` on flex children that must shrink.

## Container queries
```css
.card-wrap { container: card / inline-size; }        /* name / type */
.card { display: grid; gap: 1rem }
@container card (inline-size >= 32rem) {
  .card { grid-template-columns: 12rem 1fr }
}
/* units: cqw, cqi, cqb relative to the container */
.card h2 { font-size: clamp(1.1rem, 4cqi, 1.6rem) }
```
- The queried element must be an ancestor with `container-type` (`inline-size` almost always; `size` needs fixed block size). A container cannot query itself: query styles apply to descendants.
- `container-type` creates containment (layout/style/inline-size): it can change stacking and sizing, so apply to a wrapper.
- Name containers when nested to avoid matching the wrong one.
- Range syntax: `(inline-size >= 30rem)`, `(20rem < inline-size < 50rem)`.
- Style queries `@container style(--variant: compact)` for custom-property values: verify support in target browsers.
- Prefer container queries for reusable components; keep media queries for global structure, `prefers-*` features, `hover`/`pointer` capability.

## Media feature cheat
`(width >= 48rem)`, `(prefers-color-scheme: dark)`, `(prefers-reduced-motion: reduce)`, `(hover: hover) and (pointer: fine)`, `(forced-colors: active)`, `(prefers-contrast: more)`, `print`. Use `rem` breakpoints so zoom/font-size changes reflow.

## Fluid sizing
```css
:root {
  --step-0: clamp(1rem, 0.95rem + 0.25vw, 1.125rem);
  --step-2: clamp(1.5rem, 1.2rem + 1.5vw, 2.25rem);
  --space-m: clamp(1rem, 0.8rem + 1vw, 1.75rem);
}
```
Always include a `rem` term in `clamp()` so user font-size preferences still scale (WCAG 1.4.4). Test at 200% zoom.

## Sizing and flow
- `inline-size`/`block-size`, `margin-inline`, `padding-block`, `inset-inline-start` (logical properties) so RTL works.
- `aspect-ratio: 16/9` + `object-fit: cover` for media.
- Intrinsic: `width: min(100% - 2rem, 70rem); margin-inline: auto`.
- Viewport units: `dvh` for mobile browser chrome, `svh` for stable minimum; avoid `100vh` for full-height app shells.
- `position: sticky` needs an overflow-free ancestor chain; `top: 0` plus `z-index` token.
- `scroll-margin-top` for anchors under sticky headers; `scroll-snap-type` for carousels with visible controls.
- `gap` replaces margin hacks; `:where(.stack) > * + * { margin-block-start: var(--space) }` is OK for flow spacing.

## Anchor positioning (verify support)
`anchor-name` + `position-anchor` + `position-area` position tooltips/menus relative to a trigger without JS. Provide a JS/fallback positioning path until Baseline in your targets.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Grid item overflows | track `1fr` min-content | `minmax(0,1fr)` |
| Flex child won't shrink / text overflows | `min-width:auto` | `min-inline-size:0`, `overflow-wrap:anywhere` |
| Container query never fires | no `container-type` on ancestor / query on self | wrapper container |
| Layout jumps on mobile | `100vh` | `100dvh` |
| `position: fixed` child trapped | ancestor has `transform`/`contain` | move out of that ancestor |
| Subgrid rows misaligned | parent lacks explicit rows span | `grid-row: span 3; grid-template-rows: subgrid` |
| Horizontal scrollbar | `100vw` includes scrollbar | use `100%` |

## Checklist
- [ ] Components use container queries; page uses media queries
- [ ] Logical properties; no fixed pixel widths for text blocks
- [ ] Tested at 320px, 200% zoom, RTL, long strings
- [ ] `dvh/svh` used for full-height shells
