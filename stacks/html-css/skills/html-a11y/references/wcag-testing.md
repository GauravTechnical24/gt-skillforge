# Accessibility testing and WCAG 2.2 quick map
Read when: auditing a page, setting up automated a11y checks in CI, or deciding what "done" means for accessibility.
Targets: WCAG 2.2 AA (W3C Recommendation 2023-10-05), axe-core, Playwright. Check package versions with `npm view`.

## What WCAG 2.2 added (AA relevant)
| SC | Rule | Practical check |
|---|---|---|
| 2.4.11 Focus Not Obscured (Min) | focused item not fully hidden by sticky UI | `scroll-padding`/`scroll-margin` |
| 2.5.7 Dragging Movements | drag has single-pointer alternative | buttons for reorder |
| 2.5.8 Target Size (Min) | targets >= 24x24 CSS px (or spacing) | `min-block-size: 24px` |
| 3.2.6 Consistent Help | help link in same place across pages | shared layout |
| 3.3.7 Redundant Entry | don't ask twice in one flow | prefill/autocomplete |
| 3.3.8 Accessible Authentication (Min) | no cognitive test; allow paste/password managers | no `autocomplete="off"` on login |
4.1.1 Parsing was removed in 2.2.

## Automated layer (catches ~30-40% of issues)
```ts
// e2e/a11y.spec.ts
import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

for (const path of ["/", "/pricing", "/login"]) {
  test(`a11y ${path}`, async ({ page }) => {
    await page.goto(path);
    const r = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag22aa"])
      .analyze();
    expect(r.violations).toEqual([]);
  });
}
```
- Test states too: open dialog, error form, menu expanded, dark mode.
- Also: `eslint-plugin-jsx-a11y` for JSX, `html-validate` for static HTML, Lighthouse CI accessibility score as a floor (not a proof).
- Allowlist known issues by rule id + selector with a ticket reference, never by disabling rules globally.

## Manual layer (every release for changed UI)
1. **Keyboard only**: Tab/Shift+Tab/Enter/Space/Esc/arrows; no traps; order logical; focus visible.
2. **Zoom/reflow**: 200% text zoom and 320 CSS px width (400% zoom): no horizontal scroll for content, nothing clipped.
3. **Screen reader smoke**: VoiceOver+Safari (macOS/iOS), NVDA+Firefox/Chrome (Windows), TalkBack (Android). Check: page title, landmarks list, headings list, form labels, error announcement, dialog open/close.
4. **Contrast**: text 4.5:1, large text 3:1, UI components/focus indicators 3:1. Check in both themes and on hover/disabled-but-informative states.
5. **Reduced motion, forced colors, text spacing** (line-height 1.5, paragraph spacing 2x, letter 0.12em, word 0.16em: no loss of content).
6. **Cognitive**: plain labels, errors say how to fix, no timeouts without warning/extend.

## Reporting format (for findings)
`SC id | severity | location (URL + selector) | observed | expected | fix`. Severity: blocker (cannot complete task), major (workaround hard), minor.

## Component-level contract (put in design-system docs)
Each component documents: role/element, accessible name source, keyboard keys, focus behaviour, states announced, contrast tokens, reduced-motion behaviour, tested screen reader combos.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| axe passes but form unusable | automated tools can't judge label quality or order | manual pass |
| Color contrast fails only in dark mode | tokens not themed | audit both themes |
| Test flaky on animations | focus checked mid-transition | wait for `toBeFocused()`; disable motion in test config (`reducedMotion: "reduce"`) |
| Overlay widgets promise "auto-fix" | none replace real fixes | remove; fix source markup |
| `autocomplete="off"` on login | blocks password managers (3.3.8) | use `username`/`current-password` |

## Checklist
- [ ] axe in CI on key routes and key states
- [ ] Manual keyboard + zoom + one screen reader pass per release
- [ ] Contrast verified for both themes
- [ ] Accessibility statement/contact route if public-facing (legal requirements vary: verify per jurisdiction, e.g. EAA in EU since 2025-06-28)
