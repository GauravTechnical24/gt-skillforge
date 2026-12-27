---
name: css-design-system
description: Use for CSS design tokens, theming and dark mode, component CSS architecture, layout primitives, brand themes and choosing a styling methodology (CSS Modules, Tailwind, plain layers).
---

# CSS design system

## Quick rules
- Three token tiers: primitive (raw scale) -> semantic (`--color-text`, `--space-4`) -> component (`--btn-bg`). Components use semantic/component tokens only.
- Name tokens by role, not appearance; no raw hex or px outside the token file (Stylelint rule).
- Theme with `color-scheme: light dark` plus `light-dark()`; a `data-theme` attribute toggles `color-scheme`. Set the theme in an inline head script to avoid a flash. Verify `light-dark()` support in your browser targets.
- Contrast-check every semantic foreground/background pair in every theme (4.5:1 text, 3:1 UI); support `forced-colors` and `prefers-contrast`.
- Derive hover/pressed/disabled with `color-mix(in oklch, ...)` instead of adding tokens.
- Brand/tenant themes override semantic tokens on a wrapper; never fork components.
- One styling methodology per codebase; zero-runtime only for new work (CSS Modules, utilities, or plain layered CSS).
- Components expose knobs as custom properties and state via `aria-*`/`data-*` attributes; they never set their own outer margin.
- Layout primitives (stack, cluster, grid-auto, wrapper) compose spacing; spacing comes from the parent.
- Buttons/inputs: focus-visible ring, min target 24 px (prefer 40-44), `font-size >= 16px` on inputs, disabled and error states designed.
- z-index scale via tokens plus `isolation: isolate` per component.
- Document each component (markup, knobs, states, a11y notes) and add visual regression tests.
- Token changes are breaking: keep aliases for one release, version the package.

## Decision table
| Situation | Pick |
|---|---|
| Single app, small team | one tokens CSS file in `@layer tokens` |
| Many apps/brands | tokens in JSON (Style Dictionary or similar) -> CSS variables |
| Tailwind project | tokens in `@theme`; map runtime vars with `@theme inline` |
| Need multi-theme runtime switch | `color-scheme` + `light-dark()` or attribute-scoped overrides |

## References
| File | Read when |
|---|---|
| `references/tokens-theming.md` | defining tokens, light/dark/high-contrast themes, theme switcher, brand theming |
| `references/component-css-patterns.md` | methodology choice, layout primitives, button/card/field CSS, lint rules |
