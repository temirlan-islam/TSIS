# Temirlan Islam — Editorial Student Workbench

A calm, zero-dependency, 5-page trilingual (**Kazakh · Russian · English**) personal portfolio built in pure HTML5, modular CSS3, and modular vanilla JavaScript for **Temirlan Islam** (Қазақша: *Ислам Темірлан*) — 3rd-year Information Systems student at **KBTU** (Software Engineering TSIS #01).

### Design Synthesis (3 TSIS #01 Course References)
- **Mihail Eric (`mihaileric.com`):** Sticky left editorial profile rail with circular portrait (`assets/img/avatar.jpg`) across all 5 pages uniting engineering, teaching/mentoring, languages, and current work (collapsing cleanly on mobile).
- **Lex Fridman (`lexfridman.com`):** Distraction-free top navigation, clear topic grouping (`projects.html`), and direct links without bloated hero banners.
- **Andrej Karpathy (`karpathy.ai`):** Vertical chronological timeline with stage/year markers (`index.html` preview + full narrative on `education.html`) and restrained, high-readability typography (`Bitter`, `Golos Text`, `JetBrains Mono` — all supporting Kazakh Cyrillic `ә, ғ, қ, ң, ө, ұ, ү, һ, і`).
- **Palette:** Warm off-white paper (`#F8F6F0`), crisp ink (`#141413`), muted rules (`#D9D4C7`), white cards (`#FFFFFF`), with quiet FC Barcelona Blaugrana accents (`#004D98` primary blue, `#A50044` garnet highlights).

## Sitemap (5 Pages)

- `index.html` — Sticky circular-portrait profile rail, honest origin intro (*Ashybulak → 120 ENT → KBTU*), **Currently** status notebook, and concise chronological path.
- `education.html` — Full Karpathy-style vertical chronological timeline (*Ashybulak/Pioneer → School #125 Taraz & 120 ENT → KBTU SITE 2024–2028 → Summer Assistant with my brother → Teaching Younger Classes → AI Hackathons*) and 6 KBTU coursework cards.
- `projects.html` — Lex-Fridman-style grouped technical index (*Shinobi: Combo Clash* Unity 2D, Django REST & PostgreSQL coursework, Arduino & Electronics, Competitive Programming, AI Hackathons) with category filtering and expandable architecture notes.
- `beyond.html` — **Anime & Cinema Cover Gallery** (`assets/img/*.jpg`) + animated `1,840+` episode counter (`1,120` One Piece + `720` Naruto), **Japanese Culture & A 30-Year Dream** editorial block with playable AI concept demo video (`assets/video/dream-demo.mp4`), **FC Barcelona & Lionel Messi** showcase (`barca-crest.jpg` & `messi-ucl.jpg`), Gym routine, Kazakh & Russian Lyrics Notebook + playable HTML5 `<audio>` MP3 tracks (`Tell me` & `Локоны волос`), and Honest Milestones + Unofficial Achievements board.
- `contact.html` — On-demand obfuscated email reveal & copy (`js/contact.js`), GitHub & LinkedIn links, client-side validated contact form with `#hp-website` honeypot and localized KK/RU/EN errors, and a clear Privacy & Data Ethics statement.

## Folder Structure

```text
.
├── index.html
├── education.html
├── projects.html
├── beyond.html
├── contact.html
├── css/
│   ├── tokens.css
│   ├── base.css
│   ├── components.css
│   └── pages.css
├── js/
│   ├── i18n.js
│   ├── main.js
│   └── contact.js
├── assets/
│   ├── doodles.svg
│   ├── audio/
│   │   ├── tell-me.mp3
│   │   └── lokony-volos.mp3
│   ├── img/
│   │   ├── avatar.jpg
│   │   ├── barca-crest.jpg
│   │   ├── messi-ucl.jpg
│   │   ├── one-piece.jpg
│   │   ├── naruto.jpg
│   │   ├── bakugan.jpg
│   │   └── interstellar.jpg
│   └── video/
│       └── dream-demo.mp4
├── docs/
│   └── diagrams/
│       ├── use_case.mmd
│       ├── component.mmd
│       ├── use_case.puml
│       └── component.puml
├── tests/
│   └── test_site.py
├── submission/
│   ├── 01_Report.pdf
│   ├── 03_AI_Evidence.pdf
│   ├── 04_Demo.txt
│   ├── evidence/
│   └── src/
├── README.md
├── AGENTS.md
└── LICENSE
```

## Run Locally & Test

- **Open directly over `file://`:** Double-click `index.html` in any browser. Inline mirrored SVG sprites, relative URLs, and `?lang=` persistence work with zero CORS errors.
- **Run local HTTP server:**
  ```bash
  python -m http.server 8080
  ```
  Visit `http://localhost:8080`.
- **Run automated verification suite (19 checks):**
  ```bash
  python tests/test_site.py
  ```

## Deploy to InfinityFree (`htdocs/` over HTTPS)

1. Open the **InfinityFree Client Area** → select your hosting account → open **File Manager**.
2. Enter `htdocs/` and remove any default placeholder page (`index2.html`).
3. Upload the static site files preserving directory paths:
   - `index.html`, `education.html`, `projects.html`, `beyond.html`, `contact.html`
   - `css/` (`tokens.css`, `base.css`, `components.css`, `pages.css`)
   - `js/` (`i18n.js`, `main.js`, `contact.js`)
   - `assets/` (`doodles.svg`, `audio/tell-me.mp3`, `audio/lokony-volos.mp3`, `img/avatar.jpg`, `img/barca-crest.jpg`, `img/messi-ucl.jpg`, `img/one-piece.jpg`, `img/naruto.jpg`, `img/bakugan.jpg`, `img/interstellar.jpg`, `video/dream-demo.mp4`)
4. Open **Free SSL Certificates** in the InfinityFree dashboard, issue and install a certificate (Let's Encrypt / ZeroSSL), and enforce HTTPS.
5. Verify your live `https://` URL in DevTools with zero console errors and zero mixed-content warnings.

## Media Attribution, Fonts & License

- **Poster Artwork (`assets/img/`):** The four poster images (`one-piece.jpg`, `naruto.jpg`, `bakugan.jpg`, and `interstellar.jpg`) are third-party promotional/fan artwork belonging to their respective copyright holders and are included strictly for non-commercial educational showcase in this university Software Engineering (TSIS #01) assignment.
- **Football & Editorial References (`assets/img/barca-crest.jpg`, `assets/img/messi-ucl.jpg`):** The FC Barcelona crest and Lionel Messi UEFA Champions League photo are third-party editorial/fan references belonging to their respective trademark and copyright holders, included strictly for non-commercial educational showcase in this university Software Engineering (TSIS #01) assignment.
- **AI Concept Video (`assets/video/dream-demo.mp4`):** AI-generated concept teaser illustrating a future game prototype vision (shinobi techniques and battle spheres), included strictly for personal portfolio demonstration.
- **Fonts:** **Bitter**, **Golos Text**, and **JetBrains Mono** via HTTPS Google Fonts (SIL Open Font License 1.1), verified for Kazakh Cyrillic (`ә, ғ, қ, ң, ө, ұ, ү, һ, і`).
- **License:** Source code released under the [MIT License](LICENSE). © 2026 Temirlan Islam.
