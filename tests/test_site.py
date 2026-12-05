import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
HTML_PAGES = [
    "index.html",
    "education.html",
    "projects.html",
    "beyond.html",
    "contact.html",
]
CSS_FILES = [
    "css/tokens.css",
    "css/base.css",
    "css/components.css",
    "css/pages.css",
]
JS_FILES = [
    "js/i18n.js",
    "js/main.js",
    "js/contact.js",
]
DIAGRAM_FILES = [
    "docs/diagrams/use_case.mmd",
    "docs/diagrams/component.mmd",
    "docs/diagrams/use_case.puml",
    "docs/diagrams/component.puml",
]


def read_text(rel_path: str) -> str:
    return (ROOT / rel_path).read_text(encoding="utf-8")


def parse_i18n() -> dict:
    raw = read_text("js/i18n.js").strip()
    body = re.sub(r"^window\.WORKBENCH_I18N\s*=\s*", "", raw)
    body = re.sub(r";\s*$", "", body)
    json_ready = re.sub(r'(?m)^(\s*)([a-zA-Z0-9_]+):', r'\1"\2":', body)
    return json.loads(json_ready)


class TestWorkbenchPortfolio(unittest.TestCase):
    def test_01_utf8_and_html_structure(self):
        """All repository text files decode cleanly as UTF-8 and every HTML page declares HTML5 + UTF-8."""
        files = [*HTML_PAGES, *CSS_FILES, *JS_FILES, "assets/doodles.svg", *DIAGRAM_FILES, "README.md", "AGENTS.md", "LICENSE"]
        for rel in files:
            content = read_text(rel)
            self.assertTrue(content.strip(), f"{rel} should not be empty")
        for page in HTML_PAGES:
            html = read_text(page)
            self.assertTrue(html.startswith("<!DOCTYPE html>"), f"{page} missing HTML5 doctype")
            self.assertIn('<meta charset="UTF-8">', html, f"{page} missing UTF-8 charset")
            self.assertIn("<title>", html, f"{page} missing <title>")
            self.assertIn('name="description"', html, f"{page} missing meta description")

    def test_02_landmarks_and_skip_link(self):
        """All 5 pages expose semantic landmarks, skip-to-content link, aria-current, and scroll football."""
        for page in HTML_PAGES:
            html = read_text(page)
            for marker in [
                '<a href="#main" class="skip-link"',
                "<header",
                "<nav",
                '<main id="main">',
                "<aside",
                "<section",
                "<footer",
                'aria-current="page"',
                'id="scroll-ball"',
            ]:
                self.assertIn(marker, html, f"{page} missing {marker}")

    def test_03_relative_paths_and_no_mixed_content(self):
        """Relative paths work on file:// and HTTPS with zero broken local assets and zero http:// mixed content."""
        for page in HTML_PAGES:
            html = read_text(page)
            for target in HTML_PAGES:
                self.assertIn(f'href="{target}"', html, f"{page} missing link to {target}")
                self.assertIn(f'data-base-href="{target}"', html, f"{page} missing data-base-href for {target}")
            for css_file in CSS_FILES:
                self.assertIn(f'href="{css_file}"', html, f"{page} missing stylesheet {css_file}")
            self.assertIsNone(
                re.search(r'(?:href|src|action)="http://', html),
                f"{page} contains insecure http:// mixed content",
            )
            refs = re.findall(r'(?:href|src)="([^"]+)"', html)
            for ref in refs:
                if ref.startswith(("https://", "#", "mailto:", "data:")):
                    continue
                clean_ref = ref.split("?")[0].split("#")[0]
                self.assertTrue((ROOT / clean_ref).exists(), f"{page} links to missing local file: {ref}")

    def test_04_i18n_key_parity(self):
        """KK, RU, and EN dictionaries have 100% key parity and cover every HTML data-i18n* attribute."""
        data = parse_i18n()
        self.assertEqual(set(data.keys()), {"en", "ru", "kk"})
        en_keys = set(data["en"].keys())
        ru_keys = set(data["ru"].keys())
        kk_keys = set(data["kk"].keys())

        self.assertEqual(en_keys, ru_keys, f"EN vs RU key mismatch: {en_keys ^ ru_keys}")
        self.assertEqual(en_keys, kk_keys, f"EN vs KK key mismatch: {en_keys ^ kk_keys}")

        for lang, mapping in data.items():
            for key, val in mapping.items():
                self.assertIsInstance(val, str)
                self.assertTrue(val.strip(), f"Empty translation value: {lang}.{key}")

        used_keys = set()
        for page in HTML_PAGES:
            used_keys.update(re.findall(r'data-i18n(?:-aria|-alt)?="([^"]+)"', read_text(page)))
        missing = used_keys - en_keys
        self.assertEqual(missing, set(), f"HTML keys missing from i18n.js: {missing}")

    def test_05_kazakh_cyrillic_and_auyl_vocabulary(self):
        """Kazakh locale includes all 9 Kazakh Cyrillic letters and authentic Ashybulak / asyk vocabulary."""
        data = parse_i18n()
        kk_blob = " ".join(data["kk"].values())
        kk_lower = kk_blob.lower()

        for glyph in ["ә", "ғ", "қ", "ң", "ө", "ұ", "ү", "һ", "і"]:
            self.assertIn(glyph, kk_lower, f"Missing Kazakh Cyrillic letter '{glyph}' in kk dictionary")

        for term in ["ислам темірлан", "ашыбұлақ", "асық", "ауыл", "ұбт"]:
            self.assertIn(term, kk_lower, f"Missing authentic Kazakh term '{term}' in kk dictionary")

    def test_06_zero_forbidden_private_info(self):
        """No phone numbers, street/house addresses, 12-digit IINs, GPA scores, or raw email in HTML."""
        phone_re = re.compile(r"(?:\+7|8)[\s\-(]*7\d{2}[\s\-)]*\d{3}[\s\-]*\d{2}[\s\-]*\d{2}")
        iin_re = re.compile(r"\b\d{12}\b")
        gpa_num_re = re.compile(r"\bGPA\s*[:=]?\s*\d\.\d+", re.IGNORECASE)
        street_re = re.compile(r"(?:\bул\.\s*[А-ЯЁа-яё]+|\bкөшесі\s*\d+|\bapt\.?\s*\d+|\bкв\.?\s*\d+)", re.IGNORECASE)

        for rel in [*HTML_PAGES, *JS_FILES, "README.md"]:
            text = read_text(rel)
            self.assertIsNone(phone_re.search(text), f"Possible phone number in {rel}")
            self.assertIsNone(iin_re.search(text), f"Possible 12-digit IIN in {rel}")
            self.assertIsNone(gpa_num_re.search(text), f"Possible GPA number in {rel}")
            self.assertIsNone(street_re.search(text), f"Possible street/apartment address in {rel}")

        contact_html = read_text("contact.html")
        self.assertNotIn("islamtemrlan66@gmail.com", contact_html, "Raw email must not appear in contact.html")
        self.assertNotIn("mailto:", contact_html, "Raw mailto link must not appear in contact.html")

    def test_07_zero_robotics_references(self):
        """Strictly zero mentions of robotics, WRO, LEGO, or SPIKE across all source and documentation files."""
        forbidden_re = re.compile(r"\b(?:wro|lego|spike|robotics?)\b|робототехн|робот", re.IGNORECASE)
        for rel in [*HTML_PAGES, *CSS_FILES, *JS_FILES, "assets/doodles.svg", *DIAGRAM_FILES, "README.md"]:
            match = forbidden_re.search(read_text(rel))
            self.assertIsNone(match, f"Forbidden robotics reference '{match.group(0) if match else ''}' found in {rel}")

    def test_08_zero_placeholders_and_cliches(self):
        """Zero [TODO] placeholders, Lorem Ipsum, or banned AI portfolio clichés."""
        banned = [
            "[todo",
            "[insert",
            "lorem ipsum",
            "passionate",
            "cutting-edge",
            "dedicated student",
            "synergistic",
            "welcome to my portfolio",
        ]
        for rel in [*HTML_PAGES, "js/i18n.js"]:
            lower = read_text(rel).lower()
            for phrase in banned:
                self.assertNotIn(phrase, lower, f"Banned token '{phrase}' found in {rel}")

    def test_09_factual_completeness(self):
        """Key personal facts appear accurately across the five pages."""
        all_html = "\n".join(read_text(p) for p in HTML_PAGES)
        for fact in [
            "Ashybulak",
            "Pioneer",
            "Zhambyl",
            "School #125",
            "120",
            "KBTU",
            "2024–2028",
            "Java OOP",
            "Angular",
            "Django",
            "PostgreSQL",
            "Packet Tracer",
            "Summer Assistant",
            "Teaching Younger School Classes",
            "Shinobi: Combo Clash",
            "Arduino",
            "Competitive Programming",
            "AI Hackathons",
            "FC Barcelona",
            "Lionel Messi",
            "One Piece",
            "Naruto",
            "Asyk Master of Ashybulak",
            "Survived CCNA Subnets",
        ]:
            self.assertIn(fact, all_html, f"Expected verified fact missing from HTML: {fact}")

    def test_10_accessible_media_and_aria(self):
        """All SVG role=img elements carry localized aria-labels and interactive toggles declare ARIA states."""
        for page in HTML_PAGES:
            html = read_text(page)
            for svg_tag in re.findall(r'<svg[^>]*role="img"[^>]*>', html):
                self.assertIn("aria-label=", svg_tag, f"{page} SVG role=img missing aria-label")
                self.assertIn("data-i18n-aria=", svg_tag, f"{page} SVG role=img missing data-i18n-aria")
            for img_tag in re.findall(r"<img[^>]*>", html):
                self.assertIn("alt=", img_tag, f"{page} <img> missing alt attribute")
                self.assertIn("data-i18n-alt=", img_tag, f"{page} <img> missing localized data-i18n-alt hook")
            self.assertIn('aria-expanded="false"', html)
            self.assertIn('aria-controls="main-nav"', html)
            self.assertIn('aria-pressed="true"', html)

    def test_11_responsive_motion_and_palette(self):
        """CSS defines calm paper/ink/Blaugrana tokens, responsive rules, focus-visible, and safe motion."""
        tokens = read_text("css/tokens.css")
        base = read_text("css/base.css")
        comp = read_text("css/components.css")
        pages_css = read_text("css/pages.css")

        for token in ["#f8f6f0", "#ffffff", "#d9d4c7", "#141413", "#a50044", "#004d98", "--sage-soft", "--ochre-soft"]:
            self.assertIn(token, tokens, f"Missing design token {token}")

        self.assertIn(":focus-visible", base)
        self.assertIn("@media (max-width: 768px)", comp)
        self.assertIn("@media (prefers-reduced-motion: reduce)", comp)

        transitions = re.findall(r"transition\s*:\s*([^;]+);", base + "\n" + comp + "\n" + pages_css)
        allowed = {"transform", "opacity", "none"}
        for decl in transitions:
            clean = decl.replace("!important", "").strip()
            for part in clean.split(","):
                prop = part.strip().split()[0]
                self.assertIn(prop, allowed, f"Transition must animate only transform/opacity, found '{prop}'")

    def test_12_contact_honeypot_and_privacy(self):
        """Contact page enforces honeypot protection, interactive email reveal/copy, and explicit privacy boundary."""
        html = read_text("contact.html")
        js = read_text("js/contact.js")

        for marker in [
            'id="contact-form"',
            'id="hp-website"',
            'id="reveal-email-btn"',
            'id="copy-email-btn"',
            'id="sender-name"',
            'id="sender-email"',
            'id="sender-message"',
            'aria-live="polite"',
            "https://github.com/temirlan-islam",
            "https://www.linkedin.com/in/temirlan-islam-0a8942335",
        ]:
            self.assertIn(marker, html, f"contact.html missing {marker}")

        lower = html.lower()
        for word in ["phone", "address", "iin", "gpa"]:
            self.assertIn(word, lower, f"Privacy statement must explicitly address '{word}'")

        self.assertIn("hp-website", js)
        self.assertIn("fromCharCode", js)
        self.assertIn("mailto:", js)

    def test_13_signature_interactions(self):
        """Profile rail, timelines, anime counter + 4 posters, scroll ball, filters, and track players exist without the removed asyk game."""
        home = read_text("index.html")
        proj = read_text("projects.html")
        beyond = read_text("beyond.html")
        main_js = read_text("js/main.js")

        for page in HTML_PAGES:
            self.assertIn("profile-rail", read_text(page), f"{page} missing profile-rail")
        self.assertIn("karpathy-timeline", home)
        self.assertIn("karpathy-timeline", read_text("education.html"))
        self.assertIn("project-list", proj)

        self.assertNotIn('id="asyk-section"', home)
        self.assertNotIn("js/asyk.js", home)

        for cat in ["all", "game", "backend", "hardware", "algo"]:
            self.assertIn(f'data-filter="{cat}"', proj)
        self.assertEqual(len(re.findall(r'<article\b[^>]*class="[^"]*\bproject-card\b[^"]*"', proj)), 5)
        self.assertEqual(len(re.findall(r'class="project-details-btn"', proj)), 5)
        self.assertIn('href="https://github.com/temirlan-islam/unity_project-"', proj)
        self.assertIn('href="https://github.com/temirlan-islam/web_dev_project"', proj)
        self.assertIn('href="https://github.com/temirlan-islam/hackatonon-"', proj)
        edu = read_text("education.html")
        self.assertIn('href="https://kbtu.edu.kz/ru/"', edu)
        self.assertIn('href="https://125highschool.kz/?page_id=1053&amp;lang=ru"', edu)

        for num in ['data-count-to="1120"', 'data-count-to="720"', 'data-count-to="1840"']:
            self.assertIn(num, beyond)
        self.assertEqual(len(re.findall(r'class="poster-card"', beyond)), 4)
        self.assertEqual(len(re.findall(r'class="track-play-btn"', beyond)), 2)
        self.assertEqual(len(re.findall(r'class="track-seek"', beyond)), 2)
        self.assertIn('lang="en"', beyond)
        self.assertIn('lang="ru"', beyond)
        self.assertIn("Just seeing your face!", beyond)
        self.assertIn("Стереть расстояние и сжечь все мосты", beyond)

        self.assertIn("stamp-pulse", main_js)

    def test_14_required_repository_files(self):
        """All required project files exist, are non-empty, and obsolete JS files are absent."""
        required = [
            *HTML_PAGES,
            *CSS_FILES,
            *JS_FILES,
            "assets/doodles.svg",
            "assets/audio/tell-me.mp3",
            "assets/audio/lokony-volos.mp3",
            "assets/img/avatar.jpg",
            "assets/img/barca-crest.jpg",
            "assets/img/messi-ucl.jpg",
            "assets/img/one-piece.jpg",
            "assets/img/naruto.jpg",
            "assets/img/bakugan.jpg",
            "assets/img/interstellar.jpg",
            "assets/video/dream-demo.mp4",
            *DIAGRAM_FILES,
            "tests/test_site.py",
            "README.md",
            "AGENTS.md",
            "LICENSE",
        ]
        for rel in required:
            path = ROOT / rel
            self.assertTrue(path.is_file(), f"Missing required file: {rel}")
            self.assertGreater(path.stat().st_size, 0, f"File is empty: {rel}")

        for obsolete in ["js/lang.js", "js/motion.js", "js/projects.js", "js/asyk.js"]:
            self.assertFalse((ROOT / obsolete).exists(), f"Obsolete JS file still exists: {obsolete}")

    def test_15_real_audio_tracks_and_html5_player(self):
        """Real MP3 tracks live at URL-safe paths, wire into HTML5 <audio preload='metadata'>, and remove Web Audio synth."""
        beyond = read_text("beyond.html")
        main_js = read_text("js/main.js")

        for track_rel in ["assets/audio/tell-me.mp3", "assets/audio/lokony-volos.mp3"]:
            track_path = ROOT / track_rel
            self.assertTrue(track_path.is_file(), f"Missing MP3 asset: {track_rel}")
            self.assertGreater(track_path.stat().st_size, 100_000, f"MP3 asset looks unexpectedly small: {track_rel}")
            self.assertIn(f'preload="metadata" src="{track_rel}"', beyond, f"beyond.html missing HTML5 <audio> for {track_rel}")

        for old_name in ["assets/Tell me.mp3", "assets/Локоны волос.mp3"]:
            self.assertFalse((ROOT / old_name).exists(), f"Unrenamed MP3 still present: {old_name}")

        for removed_synth in ["AudioContext", "webkitAudioContext", "createOscillator", "playSoftNote"]:
            self.assertNotIn(removed_synth, main_js, f"Unused Web Audio synth symbol '{removed_synth}' still in js/main.js")

    def test_16_poster_images_and_dream_block(self):
        """All 4 poster JPGs exist, use lazy-loaded <img> with localized alt text, and the 30-year dream block exists in KK/RU/EN."""
        beyond = read_text("beyond.html")
        i18n = parse_i18n()

        posters = [
            ("assets/img/one-piece.jpg", "alt_poster_op"),
            ("assets/img/naruto.jpg", "alt_poster_naruto"),
            ("assets/img/bakugan.jpg", "alt_poster_bakugan"),
            ("assets/img/interstellar.jpg", "alt_poster_cinema"),
        ]
        for rel, alt_key in posters:
            path = ROOT / rel
            self.assertTrue(path.is_file(), f"Missing poster image: {rel}")
            self.assertGreater(path.stat().st_size, 10_000, f"Poster image unexpectedly small: {rel}")
            self.assertIn(f'src="{rel}"', beyond, f"beyond.html missing <img src='{rel}'>")
            self.assertIn(f'data-i18n-alt="{alt_key}"', beyond, f"beyond.html missing localized alt key {alt_key}")
            for lang in ("en", "ru", "kk"):
                self.assertTrue(i18n[lang].get(alt_key, "").strip(), f"Empty {lang}.{alt_key}")

        self.assertEqual(len(re.findall(r'<div class="poster-art">\s*<img\b[^>]*loading="lazy"', beyond)), 4)
        self.assertIn('data-i18n="dream_title"', beyond)
        self.assertIn('data-i18n="dream_body"', beyond)
        for lang in ("en", "ru", "kk"):
            self.assertIn("Bakugan", i18n[lang]["dream_body"])
            self.assertIn("Naruto", i18n[lang]["dream_body"])
            self.assertIn("30", i18n[lang]["dream_body"])

    def test_17_circular_avatar_all_pages(self):
        """Circular profile photo exists on all 5 pages (without rail-doodles) and removed asyk game stays clean."""
        avatar_path = ROOT / "assets/img/avatar.jpg"
        self.assertTrue(avatar_path.is_file(), "Missing portrait assets/img/avatar.jpg")
        self.assertGreater(avatar_path.stat().st_size, 10_000, "avatar.jpg looks unexpectedly small")

        for page in HTML_PAGES:
            html = read_text(page)
            self.assertIsNotNone(
                re.search(r'<aside[^>]*class="[^"]*\bprofile-rail\b', html),
                f"{page} missing <aside class='profile-rail ...'>",
            )
            self.assertIn('src="assets/img/avatar.jpg"', html, f"{page} missing avatar.jpg")
            self.assertIn('width="88" height="88"', html, f"{page} avatar missing 88x88 dimensions")
            self.assertIn('data-i18n-alt="alt_avatar"', html, f"{page} avatar missing localized alt_avatar")
            self.assertNotIn("rail-doodles", html, f"{page} still contains removed rail-doodles strip")
            self.assertNotIn("Workbench marks", html, f"{page} still contains removed Workbench marks text")
            self.assertNotIn("asyk-arena", html, f"{page} still contains removed asyk mini-game")

        pages_css = read_text("css/pages.css")
        self.assertIn(".profile-avatar-img", pages_css)
        self.assertIn("border-radius: 50%", pages_css)
        self.assertIn("object-fit: cover", pages_css)
        self.assertIn("object-position: center 22%", pages_css)
        self.assertNotIn(".asyk-arena", pages_css)

        i18n = parse_i18n()
        for lang in ("en", "ru", "kk"):
            self.assertTrue(i18n[lang].get("alt_avatar", "").strip(), f"Missing {lang}.alt_avatar")
            self.assertNotIn("asyk_btn", i18n[lang], f"Stale asyk_btn key still in {lang}")

    def test_18_dream_concept_video(self):
        """AI concept demo video exists at assets/video/dream-demo.mp4 and embeds cleanly with KK/RU/EN caption."""
        video_path = ROOT / "assets/video/dream-demo.mp4"
        self.assertTrue(video_path.is_file(), "Missing video asset: assets/video/dream-demo.mp4")
        self.assertGreater(video_path.stat().st_size, 100_000, "dream-demo.mp4 looks unexpectedly small")
        self.assertFalse((ROOT / "assets/dream-demo.mp4.mp4").exists(), "Unrenamed double-extension video still present")

        beyond = read_text("beyond.html")
        for marker in [
            '<video controls playsinline preload="metadata" class="dream-video">',
            '<source src="assets/video/dream-demo.mp4" type="video/mp4">',
            'data-i18n="dream_video_badge"',
            'data-i18n="dream_video_caption"',
        ]:
            self.assertIn(marker, beyond, f"beyond.html missing dream video marker: {marker}")

        pages_css = read_text("css/pages.css")
        self.assertIn(".dream-video", pages_css)
        self.assertIn("1.5px solid var(--ink)", pages_css)

        i18n = parse_i18n()
        for lang in ("en", "ru", "kk"):
            self.assertTrue(i18n[lang].get("dream_video_badge", "").strip(), f"Empty {lang}.dream_video_badge")
            self.assertTrue(i18n[lang].get("dream_video_caption", "").strip(), f"Empty {lang}.dream_video_caption")

    def test_19_barca_and_messi_media(self):
        """FC Barcelona crest & Messi UCL photos exist, render cleanly with localized alt/captions, and have README attribution."""
        beyond = read_text("beyond.html")
        pages_css = read_text("css/pages.css")
        readme = read_text("README.md")
        i18n = parse_i18n()

        football_imgs = [
            ("assets/img/barca-crest.jpg", "alt_barca_crest", "barca_cap_crest"),
            ("assets/img/messi-ucl.jpg", "alt_messi_ucl", "barca_cap_messi"),
        ]
        for rel, alt_key, cap_key in football_imgs:
            path = ROOT / rel
            self.assertTrue(path.is_file(), f"Missing football image: {rel}")
            self.assertGreater(path.stat().st_size, 10_000, f"Football image unexpectedly small: {rel}")
            self.assertIn(f'src="{rel}"', beyond, f"beyond.html missing <img src='{rel}'>")
            self.assertIn(f'data-i18n-alt="{alt_key}"', beyond, f"beyond.html missing localized alt key {alt_key}")
            self.assertIn(f'data-i18n="{cap_key}"', beyond, f"beyond.html missing localized caption key {cap_key}")
            for lang in ("en", "ru", "kk"):
                self.assertTrue(i18n[lang].get(alt_key, "").strip(), f"Empty {lang}.{alt_key}")
                self.assertTrue(i18n[lang].get(cap_key, "").strip(), f"Empty {lang}.{cap_key}")

        self.assertEqual(len(re.findall(r'<img\b[^>]*class="barca-img[^"]*"[^>]*loading="lazy"', beyond)), 2)
        self.assertIn(".barca-img--crest", pages_css)
        self.assertIn("object-fit: contain", pages_css)
        self.assertIn(".barca-img--messi", pages_css)
        self.assertIn("object-fit: cover", pages_css)
        self.assertIn("barca-crest.jpg", readme)
        self.assertIn("messi-ucl.jpg", readme)
        self.assertIn("dream-demo.mp4", readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
