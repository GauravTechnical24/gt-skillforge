---
name: css-modern
description: Use for modern CSS and Tailwind 4: layers, nesting, container queries, grid/flex layout, fluid sizing, view transitions, animation, dark mode and Tailwind v3 to v4 migration.
---

# Modern CSS and Tailwind

## Quick rules
- Flexbox for one axis, Grid for two; `gap` over margins; logical properties (`margin-inline`, `inline-size`); `minmax(0, 1fr)` to stop blowouts.
- Components respond to their container (`container: name / inline-size`, `@container`); media queries only for page frame and user preferences (`prefers-*`, `hover`, `pointer`). Breakpoints in `rem`.
- Declare layer order once (`@layer reset, tokens, base, components, utilities;`). Unlayered CSS beats layers; vendor CSS goes in a low layer.
- Specificity <= (0,3,0): classes only, no IDs, no `!important` (except reduced-motion and utilities). `:where()` for zero-specificity defaults.
- Native nesting max 3 levels; compound selectors need `&` (`&:hover`).
- Fluid type/space with `clamp()` that always includes a `rem` term; `dvh`/`svh` not `100vh`; `aspect-ratio` for media.
- Tokens as custom properties (primitive -> semantic); `color-scheme: light dark` and `light-dark()`; see css-design-system.
- Animate only `transform`/`opacity`/`filter`; `@media (prefers-reduced-motion: reduce)` disables movement; view transitions are progressive enhancement behind feature detection.
- Gate new features with `@supports` or the project's browserslist; check MDN/Baseline status first.
- Long pages: `content-visibility: auto` + `contain-intrinsic-size`; avoid layout thrash in JS.
- Tailwind 4: `@import "tailwindcss"`, theme in `@theme`, Vite plugin `@tailwindcss/vite` or `@tailwindcss/postcss`; full literal class names only (never `bg-${x}-500`); upgrade with `npx @tailwindcss/upgrade@latest` on a clean git tree.
- Tailwind 4 browser targets: Safari 16.4+, Chrome 111+, Firefox 128+.
- Lint with Stylelint (no hex outside tokens, no IDs); visual-test components, check RTL and 200% zoom.

## Decision table
| Need | Pick |
|---|---|
| Card/sidebar adapts to its slot | container query |
| Header/nav/page grid changes | media query |
| Override third-party CSS | import it into a lower layer |
| Animate `display`/entry | `@starting-style` + `transition-behavior: allow-discrete` |
| Page/state transition | `document.startViewTransition` (feature-detect) |
| Scoped component styles | CSS Modules / `@scope` (verify support) / layers |

## References
| File | Read when |
|---|---|
| `references/cascade-layers-nesting.md` | layer architecture, specificity, nesting, `@scope`, `@property`, linting |
| `references/layout-container-queries.md` | grid/flex patterns, container queries, fluid sizing, viewport units |
| `references/view-transitions-animation.md` | view transitions, `@starting-style`, scroll-driven animation, motion a11y |
| `references/tailwind4.md` | Tailwind 4 setup, `@theme`, custom variants/utilities, v3 migration |
