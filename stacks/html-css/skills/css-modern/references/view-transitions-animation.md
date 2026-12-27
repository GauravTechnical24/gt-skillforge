# View transitions, animation, scroll effects
Read when: adding page/state transitions, entry/exit animations, scroll-driven effects, or keeping animation performant and accessible.
Targets: same-document View Transitions are Baseline (verify current status on MDN); cross-document (`@view-transition`) and scroll-driven animations: verify per browser before depending on them. Always progressive enhancement.

## Same-document view transition (SPA / state change)
```js
function go(update) {
  if (!document.startViewTransition) return update();      // fallback: no animation
  return document.startViewTransition(update).finished;
}
go(() => render(nextState));    // update must synchronously/awaitably update DOM
```
```css
::view-transition-old(root) { animation: 150ms ease-out both fade-out }
::view-transition-new(root) { animation: 250ms ease-in both fade-in }

.thumb { view-transition-name: hero }          /* shared element; name must be UNIQUE per snapshot */
::view-transition-group(hero) { animation-duration: 300ms }
```
- Unique `view-transition-name` per element at capture time; set dynamically for list items (`style="view-transition-name: item-42"`), remove from non-participants.
- Use `view-transition-class` to style groups of names together (verify support).
- Types: `document.startViewTransition({ update, types: ["forward"] })` with `:active-view-transition-type(forward)` (verify support).
- While running, the page is non-interactive (snapshot overlay): keep transitions <= 300 ms.
- React/Next/Vue: framework wrappers exist (React `<ViewTransition>` is in React canary/experimental channels: verify before use); otherwise call the API from route-change hooks.

## Cross-document (MPA)
```css
@view-transition { navigation: auto }          /* both pages, same-origin */
```
Add `<link rel="expect" href="#main" blocking="render">` style render-blocking hints only if documented for your browsers (verify). Use `pageswap`/`pagereveal` events to tweak per-navigation. Same origin only.

## Entry/exit with CSS only
```css
.toast { opacity: 1; translate: 0; transition: opacity .2s, translate .2s, display .2s allow-discrete, overlay .2s allow-discrete }
.toast[hidden] { opacity: 0; translate: 0 .5rem; display: none }
@starting-style { .toast { opacity: 0; translate: 0 .5rem } }
```
`@starting-style` defines the first-frame values; `transition-behavior: allow-discrete` lets `display`/`overlay` flip after the animation. Works for `popover` and `dialog` top-layer elements.

## Animating `height: auto`
`interpolate-size: allow-keywords` on `:root` enables `transition: height` to/from `auto` (verify support). Fallback: grid trick `grid-template-rows: 0fr -> 1fr` with the child `overflow:hidden; min-block-size:0`.

## Scroll-driven (verify support; gate with @supports)
```css
@supports (animation-timeline: view()) {
  .reveal { animation: rise linear both; animation-timeline: view(); animation-range: entry 0% cover 30% }
  @keyframes rise { from { opacity: 0; translate: 0 2rem } to { opacity: 1; translate: 0 } }
}
```
Never gate content visibility on it: unsupported browsers must see content normally.

## Performance rules
| Do | Avoid |
|---|---|
| animate `transform`, `opacity`, `filter` (compositor) | `width/height/top/left/margin` |
| `will-change` for a short window before the animation, then remove | blanket `will-change` |
| `contain: layout paint` on animated widgets | animating many large blurs/shadows |
| WAAPI (`el.animate`) for JS-driven, cancelable animation | `setInterval` loops |

## Accessibility
```css
@media (prefers-reduced-motion: reduce) {
  ::view-transition-group(*), ::view-transition-old(*), ::view-transition-new(*) { animation: none !important }
}
```
- Replace large motion (parallax, zoom, slide) with fades or none; keep essential state feedback.
- No flashing > 3 times/second. Pause/stop control for auto-playing motion > 5s (WCAG 2.2.2).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| "Transition skipped" / duplicate name error | two elements share `view-transition-name` | unique names, remove after transition |
| Fixed header flickers | not named | give header its own `view-transition-name` |
| Click ignored mid-transition | snapshot overlay | shorten; avoid for frequent actions |
| Focus lost after transition | DOM replaced | set focus in update callback |
| Animation janky | animating layout props | transform/opacity |

## Checklist
- [ ] Feature-detected; unsupported browsers get instant update
- [ ] Reduced-motion disables movement
- [ ] Names unique; transition <= 300 ms; focus preserved
- [ ] Only compositor properties animated
