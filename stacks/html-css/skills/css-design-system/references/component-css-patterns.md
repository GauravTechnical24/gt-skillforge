# Component CSS patterns and architecture
Read when: authoring reusable components (button, card, form field, stack, grid), choosing a CSS methodology, or reviewing CSS for maintainability.
Targets: modern evergreen CSS (layers, nesting, container queries, logical properties). Methodology picks are preferences; follow the repo's existing one.

## Methodology decision
| Situation | Pick |
|---|---|
| Component framework (React/Vue/Svelte) with bundler | CSS Modules or framework-scoped styles + shared tokens |
| Rapid UI, design in code | Tailwind 4 utilities + small component layer |
| Design system consumed by many apps | plain CSS in layers + custom properties API, no framework lock |
| Server-rendered templates | BEM-ish classes or utility + component layer |
| Runtime CSS-in-JS | avoid for new work (runtime cost, RSC friction); use zero-runtime options |
Do not mix three approaches in one codebase.

## Layout primitives (compose, don't repeat)
```css
@layer components {
  .stack > * + * { margin-block-start: var(--stack-gap, var(--space-4)) }
  .cluster { display: flex; flex-wrap: wrap; gap: var(--cluster-gap, var(--space-3)); align-items: center }
  .grid-auto { display: grid; gap: var(--space-4); grid-template-columns: repeat(auto-fill, minmax(min(100%, var(--min, 16rem)), 1fr)) }
  .wrapper { inline-size: min(100% - 2rem, var(--max, 70rem)); margin-inline: auto }
  .switcher { display: flex; flex-wrap: wrap; gap: var(--space-4) } .switcher > * { flex: 1 1 calc((40rem - 100%) * 999) }
}
```
Expose knobs as custom properties (`--stack-gap`) instead of modifier explosions.

## Button (states + a11y baked in)
```css
@layer components {
  .btn {
    --_bg: var(--btn-bg, var(--color-action)); --_fg: var(--btn-fg, #fff);
    display: inline-flex; align-items: center; justify-content: center; gap: .5ch;
    min-block-size: 2.5rem; min-inline-size: 2.5rem; padding-inline: var(--space-4);
    border: 1px solid transparent; border-radius: var(--radius-md);
    background: var(--_bg); color: var(--_fg); font: inherit; font-weight: 600; cursor: pointer;
    transition: background-color var(--duration-fast), translate var(--duration-fast);
    &:hover { background: color-mix(in oklch, var(--_bg), black 10%) }
    &:active { translate: 0 1px }
    &:focus-visible { outline: var(--focus-ring); outline-offset: 2px }
    &:disabled, &[aria-disabled="true"] { opacity: .5; cursor: not-allowed }
    &[data-variant="ghost"] { --_bg: transparent; --_fg: var(--color-action); border-color: currentColor }
  }
}
```
State by attribute (`aria-*`, `data-*`) not by class toggling where semantics exist. Min target 24px (WCAG 2.2) and ideally 40-44px for touch.

## Card with container query
```css
.card-slot { container: card / inline-size }
.card { display: grid; gap: var(--space-3); padding: var(--space-4); border: 1px solid var(--color-border); border-radius: var(--radius-md); background: var(--color-surface) }
@container card (inline-size > 28rem) { .card { grid-template-columns: 8rem 1fr } }
```

## Form field
Label above input; `min-block-size: 2.5rem`; border 3:1 contrast; error uses border + icon + text (not color alone); `:user-invalid` for post-interaction styling; `accent-color: var(--color-action)` for checkbox/radio; `font-size >= 16px` on inputs (prevents iOS zoom); `field-sizing: content` for auto-grow textarea (verify support).

## Typography baseline
`font: 1rem/1.5 var(--font-body)`; headings `text-wrap: balance`, paragraphs `text-wrap: pretty`; `max-inline-size: 70ch`; `hyphens: auto` with `lang`; `font-variant-numeric: tabular-nums` for tables; avoid `px` font sizes.

## Utilities (small, intentional set)
`.sr-only`, `.visually-hidden-focusable`, `.flow`, `.truncate` (`overflow:hidden; text-overflow:ellipsis; white-space:nowrap`), `.line-clamp-3` (`-webkit-line-clamp` still needed; verify `line-clamp` standard).

## Document the API
Each component: markup example, custom-property knobs, `data-*` variants, states, a11y notes, and a visual test (Storybook + screenshot test). Version tokens/components with semver; changes to tokens are breaking if values or names change.

## Lint rules (Stylelint)
No IDs, no `!important` (except utilities/reduced-motion), max specificity (0,3,0), no hex outside tokens, logical properties preferred (`stylelint-use-logical`), property order optional.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Override wars | specificity inconsistent | layers + low specificity |
| Margin on component root breaks reuse | component owns outer spacing | spacing from parent (stack/gap) |
| Z-index chaos | arbitrary numbers | tokens + `isolation: isolate` on components |
| Focus ring clipped | `overflow:hidden` on parent | `outline-offset` inside or padding |
| Text overflow in i18n | fixed widths | `min-inline-size`, wrap, test with long German/Finnish strings |
| Unused CSS accumulates | no ownership | co-locate with component; coverage audit (DevTools Coverage) |

## Checklist
- [ ] One methodology; layers declared; tokens only
- [ ] Components: all states, focus-visible, disabled, RTL, 200% zoom
- [ ] No component sets its own outer margin
- [ ] Visual regression tests for design-system components
