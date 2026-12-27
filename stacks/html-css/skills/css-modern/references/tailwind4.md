# Tailwind CSS 4 (CSS-first)
Read when: setting up, theming, migrating (v3 to v4), or debugging Tailwind in a Vite/PostCSS/Next project.
Targets: Tailwind 4.3.x (verify with `npm view tailwindcss version`); browsers Safari 16.4+, Chrome 111+, Firefox 128+. Source: tailwindcss.com/docs.

## Setup
| Tool | Install | Wire-up |
|---|---|---|
| Vite | `npm i tailwindcss @tailwindcss/vite` | `plugins: [tailwindcss()]` in `vite.config.ts` |
| Next/PostCSS | `npm i tailwindcss @tailwindcss/postcss postcss` | `postcss.config.mjs`: `plugins: { "@tailwindcss/postcss": {} }` |
| CLI | `npm i tailwindcss @tailwindcss/cli` | `npx @tailwindcss/cli -i in.css -o out.css` |
```css
/* app.css */
@import "tailwindcss";
```
No `tailwind.config.js`, no `content` array: sources are auto-detected (respects `.gitignore`). Add sources/exclusions in CSS:
```css
@source "../node_modules/@acme/ui";
@source not "../legacy";
```

## Theme tokens
```css
@theme {
  --font-sans: "Inter", system-ui, sans-serif;
  --color-brand-500: oklch(0.62 0.19 260);
  --color-brand-600: oklch(0.55 0.2 260);
  --breakpoint-3xl: 120rem;
  --spacing: 0.25rem;                 /* base unit: p-4 = 1rem */
  --ease-snappy: cubic-bezier(.2, .8, .2, 1);
}
@theme inline { --color-surface: var(--surface); }   /* reference runtime vars without indirection */
```
- Namespaces drive utilities: `--color-*` -> `bg-brand-500`, `--font-*`, `--text-*`, `--radius-*`, `--shadow-*`, `--breakpoint-*`, `--animate-*`.
- Theme variables are emitted as real CSS variables (`var(--color-brand-500)`) usable in custom CSS.
- Reset a namespace: `--color-*: initial;` then define your palette.
- Dark mode default = `prefers-color-scheme`. Class/attribute toggle:
```css
@custom-variant dark (&:where([data-theme=dark], [data-theme=dark] *));
```

## Extending
```css
@utility scrollbar-hidden { scrollbar-width: none; &::-webkit-scrollbar { display: none } }
@custom-variant hocus (&:hover, &:focus-visible);   /* use: hocus:underline */
@custom-variant pointer-coarse (@media (pointer: coarse));
@layer components { .btn { @apply inline-flex items-center rounded-md px-3 py-2 font-medium } }
@plugin "@tailwindcss/typography";
@import "tailwindcss" prefix(tw);                   /* tw:flex */
```
Legacy JS config: `@config "./tailwind.config.js";` (migration bridge only).

## Usage rules
- Full literal class names only; never assemble `bg-${c}-500`. Map props to literal classes or use data-attributes/variants (`data-[state=open]:bg-brand-500`, `aria-expanded:`, `group-hover:`, `has-[:checked]:`).
- Container queries built in: `@container` on parent, `@md:grid-cols-2` on child; max variants `@max-md:`.
- Composition: `cva`/`tailwind-variants` for variants, `tailwind-merge` + `clsx` in a `cn()` helper for overrides.
- v4 syntax: `bg-black/50` opacity, `shadow-xs` (old `shadow-sm`), `rounded-xs`, `outline-hidden` (old `outline-none`), `bg-linear-to-r` (old `bg-gradient-to-r`), `grow`/`shrink`, CSS variable arbitrary values `bg-(--my-var)` (old `bg-[--my-var]`), important suffix `p-4!`.
- Default border color is `currentColor` and ring width 1px (v3 was gray-200 / 3px): set explicitly.
- Stacked variants apply left-to-right (`*:first:...`).
- Keep long class lists readable: extract a component (React/Vue), not `@apply` everywhere.

## Migration from v3
```bash
git switch -c tw4 && npx @tailwindcss/upgrade@latest   # needs Node 20+, clean git tree
```
Then: replace `@tailwind base/components/utilities` with `@import "tailwindcss"`; drop `postcss-import` and `autoprefixer`; move theme to `@theme`; fix renamed utilities; visually diff key pages. Sass/Less/Stylus preprocessors are not supported with v4.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Classes missing in prod | dynamic class names / source outside auto-detect | literal names; `@source` |
| Custom CSS beats utilities | unlayered CSS | wrap in `@layer components/utilities` |
| Colors look different | v4 uses oklch palette | pin values in `@theme` |
| `@apply` fails in a CSS module/other file | no theme context | `@reference "../app.css";` at top |
| Dark toggle ignored | default is media query | `@custom-variant dark` |
| Build slow/large | scanning huge dirs | `@source not`, check `.gitignore` |

## Checklist
- [ ] `@import "tailwindcss"` single entry; one theme in `@theme`
- [ ] No dynamic class construction
- [ ] Dark mode strategy chosen and tested
- [ ] Focus/hover states present on interactive utilities (`focus-visible:`)
