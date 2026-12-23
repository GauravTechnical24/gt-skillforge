---
name: html-a11y
description: Use for HTML structure and web accessibility: semantic elements, forms, landmarks, ARIA, keyboard support, SEO basics, WCAG checks.
---

# HTML and accessibility

- Use the native element first: `button` for actions, `a` for navigation, `label` bound to every `input`, `fieldset/legend`, `table` for data. ARIA only to fill gaps; no `div` buttons.
- One `h1`; heading levels in order; landmarks (`header`, `nav`, `main`, `footer`); skip link; `lang` on `<html>`; `<meta name="viewport" content="width=device-width, initial-scale=1">`.
- Images: meaningful `alt` (empty `alt=""` when decorative), explicit `width`/`height` to avoid layout shift, `loading="lazy"` below the fold, `fetchpriority="high"` for the LCP image.
- Forms: correct `type`/`autocomplete`/`inputmode`, visible labels, errors tied with `aria-describedby`, don't rely on color alone; server-side validation always.
- Keyboard: everything operable with Tab/Enter/Space/Esc; visible `:focus-visible`; manage focus in dialogs (`<dialog>`), menus and route changes; no keyboard traps.
- Contrast ≥4.5:1 (3:1 large text/UI); text resizes to 200%; respect `prefers-reduced-motion`.
- SEO/sharing: unique `<title>` and meta description, canonical URL, Open Graph tags, structured data only where accurate.
- Check: axe/Lighthouse, keyboard-only pass, screen-reader smoke test (VoiceOver/NVDA).
