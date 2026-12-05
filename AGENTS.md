# AGENTS.md — Coding Conventions, i18n, Privacy & Acceptance Criteria

## Scope
Static, zero-dependency, 5-page trilingual (`kk`, `ru`, `en`) personal portfolio for **Temirlan Islam** (Қазақша: *Ислам Темірлан*), 3rd-year Information Systems student at KBTU (Software Engineering TSIS #01). Synthesizes Mihail Eric's editorial two-column profile rail, Lex Fridman's clean topic grouping, and Andrej Karpathy's chronological vertical timeline. Runs cleanly both over `file://` and on InfinityFree `htdocs/` over HTTPS.

## Commands
- **Run automated verification suite (19 checks):**
  ```bash
  python tests/test_site.py
  ```
- **Run local preview server:**
  ```bash
  python -m http.server 8080
  ```

## Coding Conventions
- **Zero Frameworks / Zero Build Step:** Pure semantic HTML5, modular CSS3 (`css/tokens.css`, `css/base.css`, `css/components.css`, `css/pages.css`), and modular vanilla JavaScript (`js/i18n.js`, `js/main.js`, `js/contact.js`). Relative paths only; zero `fetch()` calls.
- **Visual Tokens:** Warm off-white paper (`#F8F6F0`), crisp ink (`#141413`), subtle rules (`#D9D4C7`), white cards (`#FFFFFF`), Blaugrana deep blue (`#004D98`) for primary links/focus, garnet (`#A50044`) for highlights/badges.
- **Inline SVG Mirroring & Local Media:** Maintain `assets/doodles.svg` as canonical doodle sprite and mirror used `<symbol>` definitions inline in each HTML page so `<use href="#..."/>` renders with zero CORS errors over `file://` and HTTPS. Local media lives in `assets/img/*.jpg` (`avatar.jpg` circular portrait on all 5 pages + 4 lazy-loaded poster cards and `barca-crest.jpg`/`messi-ucl.jpg` on `beyond.html`), `assets/audio/*.mp3`, and `assets/video/dream-demo.mp4` with localized `alt`/captions and zero external hotlinks.
- **Motion & Accessibility:** Animate strictly `transform` and `opacity`. Respect `@media (prefers-reduced-motion: reduce)`. Preserve semantic landmarks, skip-to-content link, `aria-current="page"`, `aria-pressed`, `aria-expanded`/`aria-controls`, `:focus-visible`, WCAG AA contrast, and responsive layouts from `360px` to `1440px`.

## i18n Rules
- Store 100% of visible copy, `<title>`, `<meta name="description">`, `aria-label`, `alt`, and form errors in `window.WORKBENCH_I18N` (`js/i18n.js`) with strict key parity across `kk`, `ru`, and `en`.
- Sync active language between `?lang=kk|ru|en` URL query parameter, `try/catch`-guarded `localStorage`, and `<html lang="...">`.
- Use natural, idiomatic Kazakh Cyrillic (`ә, ғ, қ, ң, ө, ұ, ү, һ, і`) with authentic terms (`Ашыбұлақ, асық, ауыл, ҰБТ`) and verify longer Russian strings wrap cleanly at `360px`.

## Privacy & Factuality Rules
- Use ONLY verified facts provided by Temirlan Islam (Ashybulak/Pioneer auyl, School #125 Taraz & 120 ENT, KBTU SITE IS 2024–2028, 6 core courses, Summer Assistant to brother, teaching younger school classes, Shinobi: Combo Clash, TaskPro Angular + Django REST web app, Arduino & Electronics, Competitive Programming, AI hackathons / Finance Assistant Flutter + DeepSeek AI, FC Barcelona/Messi, 1,840+ anime episodes, gym, Kazakh/Russian lyrics).
- NEVER include phone numbers, street/house addresses, national ID/IIN numbers, or university GPA anywhere.
- NEVER include unverified claims, fake prizes, `[TODO]` placeholders, AI clichés, or robotics/WRO/LEGO/SPIKE mentions.
- Reconstruct `islamtemrlan66@gmail.com` client-side on user click (`js/contact.js`) and guard `#contact-form` with hidden `#hp-website` honeypot field.

## Acceptance Criteria
1. All required repository files exist and are non-empty (no stale obsolete scripts).
2. `python tests/test_site.py` passes **19/19** tests.
3. Rendered pages pass browser verification at `1280px`, `360px`, and `file://` with zero console errors, zero horizontal overflow, zero broken links, and full `ҚАЗ / РУС / ENG` switching across all 5 pages.
