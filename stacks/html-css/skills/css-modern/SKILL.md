---
name: css-modern
description: Use for CSS and Tailwind: layout (flex, grid, container queries), custom properties, responsive design, dark mode, Tailwind v4 setup and migration.
---

# Modern CSS and Tailwind

- Layout: Flexbox for 1-D, Grid for 2-D, `gap` over margins, `aspect-ratio`, logical properties (`margin-inline`), `min()/max()/clamp()` for fluid sizing, `dvh` for mobile viewports.
- Responsive: mobile-first; **container queries** for components, media queries for page layout; no fixed pixel widths on text containers.
- Tokens: CSS custom properties for color/spacing/type; dark mode via `prefers-color-scheme` (+ a `data-theme` override); `color-scheme` set; `@layer` to control cascade order.
- Performance: avoid layout thrash and huge selectors; animate `transform`/`opacity`; `content-visibility: auto` for long offscreen sections; `font-display: swap`, preload critical fonts.
- Keep specificity low (classes, not IDs/`!important`); co-locate styles with components (CSS Modules, or utilities).
- **Tailwind v4 (4.3.x, 2026):** CSS-first config. `@import "tailwindcss";` and a `@theme { ... }` block replace `tailwind.config.js` for most projects; Vite via `@tailwindcss/vite`, PostCSS via `@tailwindcss/postcss`. Targets modern browsers (Safari 16.4+, Chrome 111+, Firefox 128+). Migrate with `npx @tailwindcss/upgrade@latest` on a clean git tree and review the diff. Do not build class names dynamically (`bg-${color}-500`); use full literal class names.
- Check browser support on MDN/caniuse before using very new features; add fallbacks via `@supports`.
