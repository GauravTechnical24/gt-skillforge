# Cascade layers, nesting, selectors, scope
Read when: organising a stylesheet architecture, fighting specificity, adopting native nesting, `:is/:where/:has`, `@scope`, or `@property`.
Targets: Baseline for `@layer`, nesting, `:is/:where/:has`, `@property`. `@scope` support: verify on MDN/Baseline before shipping without fallback.

## Layer architecture
```css
@layer reset, tokens, base, components, utilities, overrides;

@layer reset   { *, ::before, ::after { box-sizing: border-box } body { margin: 0 } }
@layer base    { body { font: 1rem/1.5 system-ui; color: var(--text) } a { color: var(--link) } }
@layer components { .btn { padding: .5em 1em; border-radius: var(--radius) } }
@layer utilities { .sr-only { position: absolute; inline-size: 1px; block-size: 1px; overflow: hidden; clip-path: inset(50%) } }
```
Rules:
- Declare the order once, first in the entry stylesheet. Later layers beat earlier ones regardless of specificity; **unlayered styles beat all layers**.
- `!important` inverts layer order (earlier layer wins). Avoid.
- Third-party CSS: `@import url(lib.css) layer(vendor);` placed before your order statement or listed first in it, so your layers win without specificity hacks.
- Tailwind 4 emits its own layers (`theme, base, components, utilities`): put custom CSS in `@layer components`/`utilities` to interoperate.
- Nested layers: `@layer components.card { ... }` for sub-ordering.

## Specificity toolbox
| Tool | Effect |
|---|---|
| `:where(.a .b)` | zero specificity: good for resets/defaults |
| `:is(h1,h2,h3)` | takes highest specificity of arguments |
| `:not(.x)` | specificity of argument |
| `:has(> img)` | relational parent selector; specificity of argument; avoid on huge, frequently mutating DOM scopes |
| `&` in nesting | wraps parent as `:is()` |

## Native nesting
```css
.card {
  padding: 1rem;
  & h2 { margin-block: 0 .5rem }          /* descendant */
  &:hover { box-shadow: var(--shadow-2) }  /* compound */
  &.is-active { border-color: var(--accent) }
  .dark & { background: #111 }             /* parent context */
  @media (width >= 48rem) { padding: 2rem }
  @container (inline-size > 30rem) { display: grid }
}
```
- Nest at most 2-3 levels; deep nesting recreates specificity bloat.
- Do not build names with `&-suffix` (BEM concatenation is not supported natively).
- Nested `@media`/`@container`/`@supports` are allowed and keep rules co-located.

## `@scope` (component-scoped styles)
```css
@scope (.card) to (.card__slot) {
  :scope { border: 1px solid var(--line) }
  img { border-radius: .5rem }
}
```
Donut scope stops styles reaching nested slots. Proximity beats source order. Verify browser support; fall back to layers + class names.

## `@property` typed custom properties
```css
@property --angle { syntax: "<angle>"; inherits: false; initial-value: 0deg }
.spinner { background: conic-gradient(from var(--angle), transparent, var(--accent)); animation: spin 1s linear infinite }
@keyframes spin { to { --angle: 360deg } }
```
Registered properties can be animated/interpolated and have type-checked values. Use `inherits: false` unless the value must flow down.

## Modern selectors and functions worth using
`:focus-visible`, `:focus-within`, `:user-invalid`/`:user-valid` (after interaction), `:has()`, `:is()`, `:where()`, `color-mix(in oklch, …)`, `light-dark()`, `text-wrap: balance|pretty`, `field-sizing: content` (verify support), `interpolate-size`/`calc-size()` for height:auto animation (verify support), `@starting-style` for entry transitions, `accent-color`, `scrollbar-gutter: stable`, `overscroll-behavior`, `scroll-snap`, `inert`.

## Linting and tooling
Stylelint with `stylelint-config-standard` plus: `declaration-no-important`, `selector-max-id: 0`, `selector-max-specificity: "0,3,0"`. Use Lightning CSS or your bundler for prefixing/minify; set browser targets via `browserslist`. Avoid Sass for new work unless mixins/loops are needed (native nesting + custom props cover most cases).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Utility class ignored | component CSS is unlayered | put component CSS in a layer below utilities |
| Vendor CSS beats yours | vendor unlayered | import vendor into a low layer |
| Nested rule not applied | `&` missing for compound (`.a { :hover {} }` means descendant) | write `&:hover` |
| Style leak into slot | descendant selectors too broad | `@scope ... to (...)` or child combinator |
| `:has()` slow | broad `:has()` on `body` | scope to a component root |
| Animating custom property does nothing | not registered | `@property` with syntax |

## Checklist
- [ ] Layer order declared once; no unlayered component styles
- [ ] No IDs/`!important`; specificity <= (0,3,0)
- [ ] Nesting depth <= 3
- [ ] New CSS features gated by `@supports` or accepted by browser targets
