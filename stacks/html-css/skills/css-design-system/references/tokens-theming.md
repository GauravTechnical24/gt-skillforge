# Design tokens, theming and dark mode in CSS
Read when: defining a token system, adding light/dark/high-contrast themes, theme switchers, or brand theming with custom properties.
Targets: CSS custom properties, `color-scheme`, `light-dark()` (Baseline 2024; verify target browsers), `color-mix()`, oklch, `@property`.

## Token tiers
| Tier | Example | Rule |
|---|---|---|
| Primitive | `--blue-500: oklch(0.62 0.19 260)` | raw scale values, never used in components |
| Semantic | `--color-action: var(--blue-500)` | meaning-based, themed |
| Component | `--btn-bg: var(--color-action)` | optional, overridable per instance |
Components consume semantic/component tokens only. Names describe role (`--color-text-muted`, `--space-4`, `--radius-md`), not appearance (`--light-gray`).

## Token file
```css
@layer tokens {
  :root {
    color-scheme: light dark;
    --space-1: .25rem; --space-2: .5rem; --space-3: .75rem; --space-4: 1rem; --space-6: 1.5rem; --space-8: 2rem;
    --radius-sm: .25rem; --radius-md: .5rem; --radius-pill: 999px;
    --font-body: system-ui, sans-serif; --font-mono: ui-monospace, monospace;
    --text-sm: clamp(.875rem, .85rem + .1vw, .95rem); --text-base: 1rem; --text-xl: clamp(1.25rem, 1.1rem + .6vw, 1.5rem);
    --shadow-1: 0 1px 2px rgb(0 0 0 / .12); --shadow-2: 0 4px 12px rgb(0 0 0 / .16);
    --ease-out: cubic-bezier(.2, .8, .2, 1); --duration-fast: 120ms; --duration-base: 200ms;
    --z-sticky: 100; --z-overlay: 1000; --z-toast: 1100;

    --color-bg: light-dark(#fff, #0f1115);
    --color-surface: light-dark(#f5f6f8, #171a21);
    --color-text: light-dark(#14161a, #e8eaed);
    --color-text-muted: light-dark(#4a5160, #a3aab8);
    --color-border: light-dark(#d5d9e0, #2b303b);
    --color-action: light-dark(oklch(0.52 0.2 260), oklch(0.72 0.15 260));
    --color-action-hover: color-mix(in oklch, var(--color-action), black 12%);
    --color-danger: light-dark(#b42318, #ff8a80);
    --focus-ring: 3px solid var(--color-action);
  }
}
```
Verify each foreground/background pair meets 4.5:1 (text) and 3:1 (UI) in every theme.

## Theme switcher (system, light, dark)
```css
:root[data-theme="light"] { color-scheme: light }
:root[data-theme="dark"]  { color-scheme: dark }
```
`light-dark()` follows the used `color-scheme`, so toggling `color-scheme` re-themes everything without duplicating variables. If `light-dark()` is unsupported in your targets, define overrides in `@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { … } }` plus `:root[data-theme="dark"] { … }` (duplicate block; generate it from one source).
```html
<!-- inline in <head> BEFORE CSS to avoid flash -->
<script>document.documentElement.dataset.theme = localStorage.getItem("theme") ?? "";</script>
```
Store only "light"/"dark"; absent means system. Add `<meta name="color-scheme" content="light dark">` and `<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0f1115">`. Images: `<picture>` with `media="(prefers-color-scheme: dark)"` sources, or SVG using `currentColor`.

## Brand / tenant theming
Override semantic tokens on a wrapper: `[data-brand="acme"] { --color-action: oklch(0.55 0.2 30) }`. Never fork components. Derive states with `color-mix()` (hover/pressed/disabled) rather than hand-picked extra tokens. Relative color syntax `oklch(from var(--c) calc(l - .1) c h)` is available in modern browsers (verify targets).

## High contrast and forced colors
```css
@media (prefers-contrast: more) { :root { --color-border: CanvasText } }
@media (forced-colors: active) { .btn { border: 1px solid ButtonText; forced-color-adjust: none } }
```
Use system colors (`Canvas`, `CanvasText`, `LinkText`, `ButtonFace`) inside forced-colors; don't set `forced-color-adjust: none` broadly.

## Token pipelines
Small projects: one CSS file. Larger: source of truth in JSON (W3C Design Tokens format, verify tool support) via Style Dictionary or Tokens Studio -> emit CSS variables + platform outputs. Validate contrast in CI (script comparing token pairs). Document tokens in Storybook.

## Using tokens with utility CSS
Tailwind 4: map into `@theme inline { --color-surface: var(--color-surface) }` so utilities follow runtime theme. Keep one source of truth: CSS variables.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Flash of wrong theme | theme set after first paint | inline head script |
| Form controls/scrollbars stay light | no `color-scheme` | set on `:root` |
| Component hardcodes `#fff` | bypasses tokens | lint with Stylelint `color-no-hex` outside tokens |
| Token rename breaks apps | no deprecation path | keep alias for a release |
| Shadow invisible in dark | same alpha black | separate dark shadow or border |
| Custom property typo yields invalid value silently | no fallback | `var(--x, fallback)` only where meaningful; register with `@property` |

## Checklist
- [ ] Three tiers; components use semantic tokens only
- [ ] Light + dark + system supported; no flash; `color-scheme` set
- [ ] Contrast verified per theme; forced-colors tested
- [ ] No raw hex/px outside the token file
