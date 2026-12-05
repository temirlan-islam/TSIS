import functools
import http.server
import json
import re
import shutil
import socketserver
import subprocess
import sys
import threading
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
SUBMISSION = ROOT / "submission"
EVIDENCE = SUBMISSION / "evidence"
EVIDENCE.mkdir(parents=True, exist_ok=True)

UPLOADED_HOST_SHOT = Path(
    r"C:\Users\Admin\.gemini\antigravity\brain\582fb79b-b700-457d-b2e8-f4d0c18f98c8\.user_uploaded\media_1796510720979_3772f8cf.png"
)

HTML_PAGES = ["index.html", "education.html", "projects.html", "beyond.html", "contact.html"]
LOCALES = ["kk", "ru", "en"]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):
        pass


def start_server():
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def srgb_channel(c_8bit: int) -> float:
    s = c_8bit / 255.0
    return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4


def rel_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return 0.2126 * srgb_channel(r) + 0.7152 * srgb_channel(g) + 0.0722 * srgb_channel(b)


def contrast_ratio(fg: str, bg: str) -> float:
    l1 = rel_luminance(fg)
    l2 = rel_luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


def run_contrast_audit() -> list[dict]:
    tokens_text = (ROOT / "css" / "tokens.css").read_text(encoding="utf-8")
    token_map = dict(re.findall(r"--([a-z0-9-]+)\s*:\s*(#[0-9a-fA-F]{6})", tokens_text))
    pairs = [
        ("Primary body text", "--ink", token_map["ink"], "--paper", token_map["paper"], "Body copy on warm paper"),
        ("Primary text on card", "--ink", token_map["ink"], "--paper-card", token_map["paper-card"], "Headings & copy on cards"),
        ("Muted metadata on paper", "--ink-muted", token_map["ink-muted"], "--paper", token_map["paper"], "Timestamps, labels & captions"),
        ("Muted metadata on card", "--ink-muted", token_map["ink-muted"], "--paper-card", token_map["paper-card"], "Card subtitles & nav links"),
        ("Primary link on paper", "--accent-blue", token_map["accent-blue"], "--paper", token_map["paper"], "Links & interactive accents"),
        ("Primary link on card", "--accent-blue", token_map["accent-blue"], "--paper-card", token_map["paper-card"], "Project links & active nav"),
        ("Blue badge on soft blue", "--accent-blue", token_map["accent-blue"], "--blue-soft", token_map["blue-soft"], "Blue badges & focus pills"),
        ("Garnet highlight on paper", "--accent", token_map["accent"], "--paper", token_map["paper"], "Blaugrana highlight labels"),
        ("Garnet badge on soft rose", "--accent", token_map["accent"], "--accent-soft", token_map["accent-soft"], "120 ENT & highlight badges"),
        ("Sage badge text", "--sage-ink", token_map["sage-ink"], "--sage-soft", token_map["sage-soft"], "Teaching / success badges"),
        ("Ochre badge text", "--ochre-ink", token_map["ochre-ink"], "--ochre-soft", token_map["ochre-soft"], "Hardware / amber badges"),
        ("Primary button label", "#ffffff", "#ffffff", "--accent-blue", token_map["accent-blue"], "Active lang & primary buttons"),
        ("Garnet button label", "#ffffff", "#ffffff", "--accent", token_map["accent"], "AI / action buttons"),
    ]
    results = []
    for label, fg_tok, fg_hex, bg_tok, bg_hex, usage in pairs:
        ratio = contrast_ratio(fg_hex, bg_hex)
        results.append({
            "pair": label,
            "fgToken": fg_tok,
            "fgHex": fg_hex.upper(),
            "bgToken": bg_tok,
            "bgHex": bg_hex.upper(),
            "ratio": ratio,
            "passAANormal": ratio >= 4.5,
            "passAAANormal": ratio >= 7.0,
            "usage": usage,
        })
    return results


def run_unittest_suite() -> dict:
    t0 = time.perf_counter()
    proc = subprocess.run(
        [sys.executable, str(ROOT / "tests" / "test_site.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    elapsed = round(time.perf_counter() - t0, 3)
    combined = (proc.stdout + "\n" + proc.stderr).strip()
    (EVIDENCE / "test_site_output.txt").write_text(combined + "\n", encoding="utf-8")
    if proc.returncode != 0 or "OK" not in combined or "Ran 19 tests" not in combined:
        raise RuntimeError(f"test_site.py failed (rc={proc.returncode}):\n{combined}")
    time_match = re.search(r"Ran (\d+) tests in ([0-9.]+)s", combined)
    return {
        "returncode": proc.returncode,
        "count": int(time_match.group(1)) if time_match else 19,
        "reportedTimeSec": float(time_match.group(2)) if time_match else elapsed,
        "status": "OK",
    }


USE_CASE_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: #ffffff; font-family: "Golos Text", "Segoe UI", Arial, sans-serif; color: #141413; padding: 14px; }
  .frame { width: 1040px; background: #F8F6F0; border: 1.5px solid #141413; border-radius: 6px; padding: 18px; }
  .hdr { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; border-bottom: 1px solid #D9D4C7; padding-bottom: 8px; }
  .hdr h2 { font-size: 16px; font-weight: 700; color: #141413; }
  .hdr span { font-family: "JetBrains Mono", Consolas, monospace; font-size: 11px; color: #004D98; font-weight: 700; }
  svg { display: block; width: 100%; height: auto; }
</style>
</head>
<body>
<div class="frame">
  <div class="hdr">
    <h2>Use Case UML Model — docs/diagrams/use_case.mmd</h2>
    <span>SYSTEM BOUNDARY: TEMIRLAN ISLAM PORTFOLIO</span>
  </div>
  <svg viewBox="0 0 980 470" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <marker id="arr-blue" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#004D98"/>
      </marker>
      <marker id="arr-garnet" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#A50044"/>
      </marker>
    </defs>

    <rect x="275" y="14" width="470" height="442" rx="8" fill="#FFFFFF" stroke="#141413" stroke-width="2"/>
    <text x="510" y="38" text-anchor="middle" font-size="13" font-weight="700" fill="#141413">Temirlan Islam — Developer Workbench &amp; Zine</text>

    <g transform="translate(20, 48)">
      <rect width="205" height="58" rx="29" fill="#EEF4FB" stroke="#004D98" stroke-width="1.8"/>
      <text x="102.5" y="26" text-anchor="middle" font-size="12" font-weight="700" fill="#004D98">Site Visitor</text>
      <text x="102.5" y="42" text-anchor="middle" font-size="10" fill="#524E47">Public Reader / Peer</text>
    </g>

    <g transform="translate(20, 178)">
      <rect width="205" height="58" rx="29" fill="#F9EAF0" stroke="#A50044" stroke-width="1.8"/>
      <text x="102.5" y="26" text-anchor="middle" font-size="12" font-weight="700" fill="#A50044">Recruiter / KBTU Reviewer</text>
      <text x="102.5" y="42" text-anchor="middle" font-size="10" fill="#524E47">Evaluator / Hiring Lead</text>
    </g>

    <g transform="translate(20, 324)">
      <rect width="205" height="58" rx="29" fill="#EEF4FB" stroke="#004D98" stroke-width="1.8"/>
      <text x="102.5" y="26" text-anchor="middle" font-size="11.5" font-weight="700" fill="#004D98">Keyboard &amp; Screen Reader User</text>
      <text x="102.5" y="42" text-anchor="middle" font-size="10" fill="#524E47">Assistive Technology</text>
    </g>

    <g transform="translate(778, 295)">
      <rect width="186" height="58" rx="29" fill="#F9EAF0" stroke="#A50044" stroke-width="1.8" stroke-dasharray="5 3"/>
      <text x="93" y="26" text-anchor="middle" font-size="12" font-weight="700" fill="#A50044">Spam Bot / Scraper</text>
      <text x="93" y="42" text-anchor="middle" font-size="10" fill="#524E47">Untrusted Automated Agent</text>
    </g>

    <g font-size="11" font-weight="600" fill="#141413" text-anchor="middle">
      <rect x="305" y="54" width="410" height="36" rx="18" fill="#F8F6F0" stroke="#004D98" stroke-width="1.5"/>
      <text x="510" y="76">UC1: Switch Language (KK / RU / EN) with ?lang= &amp; localStorage</text>

      <rect x="305" y="102" width="410" height="36" rx="18" fill="#F8F6F0" stroke="#141413" stroke-width="1.4"/>
      <text x="510" y="124">UC3: Explore Timeline (Ashybulak -&gt; 120 ENT -&gt; KBTU) &amp; Teaching Work</text>

      <rect x="305" y="150" width="410" height="36" rx="18" fill="#F8F6F0" stroke="#141413" stroke-width="1.4"/>
      <text x="510" y="172">UC4: Filter 5 Engineering Tracks &amp; Expand Architecture Notes</text>

      <rect x="305" y="198" width="410" height="36" rx="18" fill="#F8F6F0" stroke="#141413" stroke-width="1.4"/>
      <text x="510" y="220">UC5: Explore Anime Posters, AI Demo Video, Barça/Messi, Lyrics &amp; MP3 Tracks</text>

      <rect x="305" y="246" width="410" height="36" rx="18" fill="#F8F6F0" stroke="#004D98" stroke-width="1.5"/>
      <text x="510" y="268">UC6: Reveal &amp; Copy Obfuscated Email + GitHub / LinkedIn</text>

      <rect x="305" y="294" width="410" height="36" rx="18" fill="#F8F6F0" stroke="#141413" stroke-width="1.4"/>
      <text x="510" y="316">UC7: Validate &amp; Submit Contact Form</text>

      <rect x="305" y="342" width="410" height="36" rx="18" fill="#F8F6F0" stroke="#004D98" stroke-width="1.5"/>
      <text x="510" y="364">UC8: Navigate via Skip Link, ARIA States &amp; Keyboard</text>

      <rect x="305" y="390" width="410" height="36" rx="18" fill="#F9EAF0" stroke="#A50044" stroke-width="1.5"/>
      <text x="510" y="412" fill="#A50044">UC9: Trigger Honeypot Anti-Spam Rejection (#hp-website)</text>
    </g>

    <path d="M225 72 L303 72" stroke="#004D98" stroke-width="1.5" marker-end="url(#arr-blue)" fill="none"/>
    <path d="M225 77 L303 120" stroke="#004D98" stroke-width="1.3" marker-end="url(#arr-blue)" fill="none"/>
    <path d="M225 82 L303 166" stroke="#004D98" stroke-width="1.3" marker-end="url(#arr-blue)" fill="none"/>
    <path d="M225 88 L303 214" stroke="#004D98" stroke-width="1.3" marker-end="url(#arr-blue)" fill="none"/>
    <path d="M225 94 L303 306" stroke="#004D98" stroke-width="1.3" marker-end="url(#arr-blue)" fill="none"/>

    <path d="M225 196 L303 76" stroke="#A50044" stroke-width="1.3" marker-end="url(#arr-garnet)" fill="none"/>
    <path d="M225 202 L303 124" stroke="#A50044" stroke-width="1.3" marker-end="url(#arr-garnet)" fill="none"/>
    <path d="M225 207 L303 170" stroke="#A50044" stroke-width="1.3" marker-end="url(#arr-garnet)" fill="none"/>
    <path d="M225 213 L303 264" stroke="#A50044" stroke-width="1.5" marker-end="url(#arr-garnet)" fill="none"/>
    <path d="M225 220 L303 312" stroke="#A50044" stroke-width="1.3" marker-end="url(#arr-garnet)" fill="none"/>

    <path d="M225 346 L303 80" stroke="#004D98" stroke-width="1.3" marker-end="url(#arr-blue)" fill="none"/>
    <path d="M225 356 L303 360" stroke="#004D98" stroke-width="1.6" marker-end="url(#arr-blue)" fill="none"/>

    <path d="M778 318 L717 268" stroke="#A50044" stroke-width="1.6" stroke-dasharray="5 3" marker-end="url(#arr-garnet)" fill="none"/>
    <rect x="730" y="258" width="122" height="18" rx="3" fill="#FFFFFF" stroke="#A50044" stroke-width="0.8"/>
    <text x="791" y="270" text-anchor="middle" font-size="9.5" font-weight="700" fill="#A50044">no raw email in HTML</text>

    <path d="M778 334 L717 408" stroke="#A50044" stroke-width="1.6" stroke-dasharray="5 3" marker-end="url(#arr-garnet)" fill="none"/>
    <rect x="748" y="376" width="66" height="18" rx="3" fill="#FFFFFF" stroke="#A50044" stroke-width="0.8"/>
    <text x="781" y="388" text-anchor="middle" font-size="9.5" font-weight="700" fill="#A50044">blocked</text>
  </svg>
</div>
</body>
</html>"""


COMPONENT_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: #ffffff; font-family: "Golos Text", "Segoe UI", Arial, sans-serif; color: #141413; padding: 14px; }
  .frame { width: 1040px; background: #F8F6F0; border: 1.5px solid #141413; border-radius: 6px; padding: 18px; }
  .hdr { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; border-bottom: 1px solid #D9D4C7; padding-bottom: 8px; }
  .hdr h2 { font-size: 16px; font-weight: 700; color: #141413; }
  .hdr span { font-family: "JetBrains Mono", Consolas, monospace; font-size: 11px; color: #A50044; font-weight: 700; }
  svg { display: block; width: 100%; height: auto; }
</style>
</head>
<body>
<div class="frame">
  <div class="hdr">
    <h2>Component Architecture UML Model — docs/diagrams/component.mmd</h2>
    <span>STATIC DELIVERY: file:// OR INFINITYFREE htdocs/ HTTPS</span>
  </div>
  <svg viewBox="0 0 980 560" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <marker id="c-blue" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#004D98"/>
      </marker>
      <marker id="c-ink" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#141413"/>
      </marker>
      <marker id="c-garnet" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#A50044"/>
      </marker>
    </defs>

    <rect x="12" y="10" width="956" height="418" rx="8" fill="#FFFFFF" stroke="#141413" stroke-width="1.8"/>
    <text x="26" y="32" font-size="12" font-weight="700" fill="#141413">Static Delivery Package (file:// or InfinityFree htdocs/ HTTPS — Zero fetch(), Zero Build Step)</text>

    <rect x="26" y="44" width="928" height="92" rx="6" fill="#F8F6F0" stroke="#004D98" stroke-width="1.5"/>
    <text x="38" y="62" font-size="11" font-weight="700" fill="#004D98">5 Semantic HTML5 Pages</text>
    <g font-size="10" text-anchor="middle">
      <rect x="38" y="72" width="172" height="52" rx="4" fill="#FFFFFF" stroke="#141413" stroke-width="1.2"/>
      <text x="124" y="90" font-weight="700" fill="#141413">index.html</text>
      <text x="124" y="105" fill="#524E47" font-size="9">Sticky Rail + Currently + Path</text>

      <rect x="220" y="72" width="172" height="52" rx="4" fill="#FFFFFF" stroke="#141413" stroke-width="1.2"/>
      <text x="306" y="90" font-weight="700" fill="#141413">education.html</text>
      <text x="306" y="105" fill="#524E47" font-size="9">Karpathy Timeline + 6 Courses</text>

      <rect x="402" y="72" width="172" height="52" rx="4" fill="#FFFFFF" stroke="#141413" stroke-width="1.2"/>
      <text x="488" y="90" font-weight="700" fill="#141413">projects.html</text>
      <text x="488" y="105" fill="#524E47" font-size="9">Grouped Showcase + Filters</text>

      <rect x="584" y="72" width="172" height="52" rx="4" fill="#FFFFFF" stroke="#141413" stroke-width="1.2"/>
      <text x="670" y="90" font-weight="700" fill="#141413">beyond.html</text>
      <text x="670" y="105" fill="#524E47" font-size="9">Posters, Video, Barça, MP3</text>

      <rect x="766" y="72" width="174" height="52" rx="4" fill="#FFFFFF" stroke="#141413" stroke-width="1.2"/>
      <text x="853" y="90" font-weight="700" fill="#141413">contact.html</text>
      <text x="853" y="105" fill="#524E47" font-size="9">Email Reveal + Honeypot Form</text>
    </g>

    <rect x="26" y="158" width="454" height="128" rx="6" fill="#F8F6F0" stroke="#141413" stroke-width="1.3"/>
    <text x="38" y="176" font-size="11" font-weight="700" fill="#141413">4 Modular CSS3 Files</text>
    <g font-size="9.5">
      <rect x="38" y="186" width="208" height="40" rx="4" fill="#FFFFFF" stroke="#D9D4C7"/>
      <text x="48" y="203" font-weight="700">css/tokens.css</text>
      <text x="48" y="217" fill="#524E47">#F8F6F0 Paper, #004D98 / #A50044</text>

      <rect x="258" y="186" width="208" height="40" rx="4" fill="#FFFFFF" stroke="#D9D4C7"/>
      <text x="268" y="203" font-weight="700">css/base.css</text>
      <text x="268" y="217" fill="#524E47">Bitter / Golos / JetBrains Mono + A11y</text>

      <rect x="38" y="234" width="208" height="40" rx="4" fill="#FFFFFF" stroke="#D9D4C7"/>
      <text x="48" y="251" font-weight="700">css/components.css</text>
      <text x="48" y="265" fill="#524E47">Header, Cards, Reduced Motion</text>

      <rect x="258" y="234" width="208" height="40" rx="4" fill="#FFFFFF" stroke="#D9D4C7"/>
      <text x="268" y="251" font-weight="700">css/pages.css</text>
      <text x="268" y="265" fill="#524E47">Sticky Rail, Timeline, Posters, Video</text>
    </g>

    <rect x="500" y="158" width="454" height="128" rx="6" fill="#F8F6F0" stroke="#A50044" stroke-width="1.3"/>
    <text x="512" y="176" font-size="11" font-weight="700" fill="#A50044">Media Assets &amp; Automated QA</text>
    <g font-size="9.5">
      <rect x="512" y="186" width="430" height="42" rx="4" fill="#FFFFFF" stroke="#D9D4C7"/>
      <text x="522" y="203" font-weight="700">Local Media Assets (assets/)</text>
      <text x="522" y="218" fill="#524E47">doodles.svg · img/* (7 JPGs) · audio/*.mp3 (2 tracks) · video/dream-demo.mp4</text>

      <rect x="512" y="236" width="430" height="40" rx="4" fill="#F9EAF0" stroke="#A50044"/>
      <text x="522" y="253" font-weight="700" fill="#A50044">tests/test_site.py (Automated QA)</text>
      <text x="522" y="267" fill="#524E47">19 unittest checks: UTF-8, landmarks, i18n parity, privacy, zero robotics, media</text>
    </g>

    <rect x="26" y="304" width="928" height="110" rx="6" fill="#EEF4FB" stroke="#004D98" stroke-width="1.5"/>
    <text x="38" y="322" font-size="11" font-weight="700" fill="#004D98">3 Modular Vanilla JavaScript Files</text>
    <g font-size="9.5">
      <rect x="38" y="332" width="286" height="68" rx="4" fill="#FFFFFF" stroke="#004D98" stroke-width="1.2"/>
      <text x="50" y="352" font-weight="700" fill="#004D98">js/i18n.js</text>
      <text x="50" y="368" fill="#524E47">window.WORKBENCH_I18N dictionary</text>
      <text x="50" y="384" fill="#524E47">249 keys x 3 locales (KK / RU / EN)</text>

      <rect x="342" y="332" width="302" height="68" rx="4" fill="#FFFFFF" stroke="#004D98" stroke-width="1.2"/>
      <text x="354" y="352" font-weight="700" fill="#004D98">js/main.js</text>
      <text x="354" y="368" fill="#524E47">i18n sync, mobile drawer, IntersectionObserver,</text>
      <text x="354" y="384" fill="#524E47">scroll ball, project filters, counters, HTML5 audio</text>

      <rect x="662" y="332" width="278" height="68" rx="4" fill="#FFFFFF" stroke="#A50044" stroke-width="1.2"/>
      <text x="674" y="352" font-weight="700" fill="#A50044">js/contact.js</text>
      <text x="674" y="368" fill="#524E47">On-demand email reconstruction &amp; clipboard,</text>
      <text x="674" y="384" fill="#524E47">client-side validation &amp; #hp-website honeypot</text>
    </g>

    <rect x="12" y="446" width="956" height="102" rx="8" fill="#FFFFFF" stroke="#141413" stroke-width="1.5"/>
    <text x="26" y="468" font-size="11.5" font-weight="700" fill="#141413">Browser Runtime APIs</text>
    <g font-size="9.5" text-anchor="middle">
      <rect x="28" y="482" width="220" height="50" rx="4" fill="#F8F6F0" stroke="#D9D4C7"/>
      <text x="138" y="504" font-weight="700">URLSearchParams &amp; History API</text>
      <text x="138" y="520" fill="#524E47">?lang=kk|ru|en persistence</text>

      <rect x="262" y="482" width="220" height="50" rx="4" fill="#F8F6F0" stroke="#D9D4C7"/>
      <text x="372" y="504" font-weight="700">localStorage</text>
      <text x="372" y="520" fill="#524E47">try/catch guarded locale cache</text>

      <rect x="496" y="482" width="220" height="50" rx="4" fill="#F8F6F0" stroke="#D9D4C7"/>
      <text x="606" y="504" font-weight="700">IntersectionObserver &amp; rAF</text>
      <text x="606" y="520" fill="#524E47">Reveals, counters &amp; scroll ball</text>

      <rect x="730" y="482" width="220" height="50" rx="4" fill="#F8F6F0" stroke="#D9D4C7"/>
      <text x="840" y="504" font-weight="700">HTML5 Media &amp; Clipboard API</text>
      <text x="840" y="520" fill="#524E47">&lt;audio&gt;, &lt;video&gt;, copy fallback</text>
    </g>

    <path d="M250 136 L250 156" stroke="#141413" stroke-width="1.5" marker-end="url(#c-ink)" fill="none"/>
    <path d="M680 136 L680 156" stroke="#141413" stroke-width="1.5" marker-end="url(#c-ink)" fill="none"/>
    <path d="M488 136 L488 302" stroke="#004D98" stroke-width="1.6" marker-end="url(#c-blue)" fill="none"/>
    <path d="M853 124 L853 330" stroke="#A50044" stroke-width="1.5" marker-end="url(#c-garnet)" fill="none"/>
    <path d="M342 366 L326 366" stroke="#004D98" stroke-width="1.5" marker-end="url(#c-blue)" fill="none"/>
    <path d="M180 414 L180 480" stroke="#004D98" stroke-width="1.4" marker-end="url(#c-blue)" fill="none"/>
    <path d="M372 414 L372 480" stroke="#004D98" stroke-width="1.4" marker-end="url(#c-blue)" fill="none"/>
    <path d="M606 414 L606 480" stroke="#004D98" stroke-width="1.4" marker-end="url(#c-blue)" fill="none"/>
    <path d="M800 400 L800 480" stroke="#A50044" stroke-width="1.4" marker-end="url(#c-garnet)" fill="none"/>
  </svg>
</div>
</body>
</html>"""


def main():
    test_summary = run_unittest_suite()
    contrast_results = run_contrast_audit()

    if UPLOADED_HOST_SHOT.is_file():
        shutil.copy2(UPLOADED_HOST_SHOT, EVIDENCE / "deployment_infinityfree_filemanager.png")

    httpd, port = start_server()
    base_url = f"http://127.0.0.1:{port}"

    results = {
        "unittest": test_summary,
        "contrast": contrast_results,
        "http_matrix": [],
        "file_matrix": [],
        "interactions": {},
        "live_probe": {},
        "screenshots": [],
    }

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, channel="chrome")

            # 1. Full 30-combo HTTP matrix (5 pages x 3 locales x 2 viewports)
            for vp_name, vp in [("desktop", {"width": 1280, "height": 800}), ("mobile", {"width": 360, "height": 780})]:
                ctx = browser.new_context(viewport=vp, device_scale_factor=2)
                page = ctx.new_page()
                errs = []
                page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                page.on("pageerror", lambda e: errs.append(str(e)))

                for html_file in HTML_PAGES:
                    for lang in LOCALES:
                        errs.clear()
                        page.goto(f"{base_url}/{html_file}?lang={lang}", wait_until="load", timeout=25000)
                        page.wait_for_timeout(120)
                        m = page.evaluate("""(expectedLang) => {
                            const avatar = document.querySelector('.profile-avatar-img');
                            const navLinks = Array.from(document.querySelectorAll('a[data-nav-link]'));
                            return {
                                htmlLang: document.documentElement.lang,
                                scrollWidth: document.documentElement.scrollWidth,
                                innerWidth: window.innerWidth,
                                overflow: document.documentElement.scrollWidth > window.innerWidth,
                                avatarOk: Boolean(avatar && avatar.complete && avatar.naturalWidth > 200),
                                skipLinkOk: Boolean(document.querySelector('.skip-link')),
                                landmarksOk: ['header', 'nav', 'main', 'aside', 'footer'].every(t => Boolean(document.querySelector(t))),
                                navLangOk: navLinks.length >= 5 && navLinks.every(a => (a.getAttribute('href') || '').endsWith('?lang=' + expectedLang))
                            };
                        }""", lang)
                        results["http_matrix"].append({
                            "viewport": vp_name,
                            "page": html_file,
                            "lang": lang,
                            "errors": len(errs),
                            "errorMessages": list(errs),
                            **m,
                        })
                ctx.close()

            # 2. Full 15-combo direct file:// matrix (5 pages x 3 locales) + screenshot
            fctx = browser.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=2)
            fpage = fctx.new_page()
            ferrs = []
            fpage.on("console", lambda m: ferrs.append(m.text) if m.type == "error" else None)
            fpage.on("pageerror", lambda e: ferrs.append(str(e)))

            for html_file in HTML_PAGES:
                for lang in LOCALES:
                    ferrs.clear()
                    fpage.goto((ROOT / html_file).as_uri() + f"?lang={lang}", wait_until="load", timeout=25000)
                    fpage.wait_for_timeout(120)
                    m = fpage.evaluate("""(expectedLang) => {
                        const avatar = document.querySelector('.profile-avatar-img');
                        const navLinks = Array.from(document.querySelectorAll('a[data-nav-link]'));
                        const symbols = document.querySelectorAll('svg.svg-sprite symbol');
                        return {
                            htmlLang: document.documentElement.lang,
                            scrollWidth: document.documentElement.scrollWidth,
                            innerWidth: window.innerWidth,
                            overflow: document.documentElement.scrollWidth > window.innerWidth,
                            avatarOk: Boolean(avatar && avatar.complete && avatar.naturalWidth > 200),
                            inlineSymbols: symbols.length,
                            navLangOk: navLinks.length >= 5 && navLinks.every(a => (a.getAttribute('href') || '').endsWith('?lang=' + expectedLang))
                        };
                    }""", lang)
                    results["file_matrix"].append({
                        "page": html_file,
                        "lang": lang,
                        "errors": len(ferrs),
                        "errorMessages": list(ferrs),
                        **m,
                    })
                    if html_file == "index.html" and lang == "kk":
                        fpage.wait_for_timeout(150)
                        fname = "index_kk_1280x800_file.png"
                        fpage.screenshot(path=str(EVIDENCE / fname))
                        results["screenshots"].append(fname)

            # Test cross-page ?lang= link click directly on file://
            fpage.goto((ROOT / "index.html").as_uri() + "?lang=kk", wait_until="load", timeout=25000)
            fpage.click('a[data-nav-link][data-base-href="education.html"]')
            fpage.wait_for_load_state("load")
            file_nav_lang = fpage.evaluate("() => document.documentElement.lang")
            file_nav_href = fpage.url
            fctx.close()

            # 3. Interactive Functional Checks & Genuine HTTP Screenshots
            dctx = browser.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=2)
            dp = dctx.new_page()

            # 3a. Index & live language switching + cross-page persistence
            dp.goto(f"{base_url}/index.html?lang=en", wait_until="load", timeout=25000)
            dp.wait_for_timeout(250)
            dp.screenshot(path=str(EVIDENCE / "index_en_1280x800_http.png"))
            results["screenshots"].append("index_en_1280x800_http.png")

            switch_seq = {}
            for code in ["kk", "ru", "en"]:
                dp.click(f'.lang-btn[data-lang="{code}"]')
                dp.wait_for_timeout(80)
                switch_seq[code] = dp.evaluate("() => ({ lang: document.documentElement.lang, title: document.title })")
            dp.click('.lang-btn[data-lang="kk"]')
            dp.click('a[data-nav-link][data-base-href="education.html"]')
            dp.wait_for_load_state("load")
            http_nav_lang = dp.evaluate("() => document.documentElement.lang")
            results["interactions"]["langSwitch"] = {
                "sequence": switch_seq,
                "crossPageHttpLangAfterClick": http_nav_lang,
                "crossPageFileLangAfterClick": file_nav_lang,
                "fileNavEndsWithLangKk": "education.html?lang=kk" in file_nav_href,
            }

            # 3b. Education desktop screenshot
            dp.goto(f"{base_url}/education.html?lang=en", wait_until="load", timeout=25000)
            dp.wait_for_timeout(250)
            dp.screenshot(path=str(EVIDENCE / "education_en_1280x800_http.png"))
            results["screenshots"].append("education_en_1280x800_http.png")

            # 3c. Projects desktop screenshot + filters + expandable architecture notes
            dp.goto(f"{base_url}/projects.html?lang=en", wait_until="load", timeout=25000)
            dp.wait_for_timeout(250)
            dp.screenshot(path=str(EVIDENCE / "projects_en_1280x800_http.png"))
            results["screenshots"].append("projects_en_1280x800_http.png")

            filter_counts = {}
            for cat in ["all", "game", "backend", "hardware", "algo"]:
                dp.click(f'.filter-btn[data-filter="{cat}"]')
                dp.wait_for_timeout(60)
                filter_counts[cat] = dp.evaluate("""() => ({
                    visibleCards: Array.from(document.querySelectorAll('.project-card')).filter(c => !c.hidden).length,
                    countText: document.getElementById('project-count')?.textContent || ''
                })""")
            dp.click('.filter-btn[data-filter="all"]')
            first_toggle = dp.locator(".project-details-btn").first
            before_exp = first_toggle.get_attribute("aria-expanded")
            first_toggle.click()
            after_exp = first_toggle.get_attribute("aria-expanded")
            panel_id = first_toggle.get_attribute("aria-controls")
            panel_hidden = dp.evaluate("(id) => document.getElementById(id).hidden", panel_id)
            results["interactions"]["projects"] = {
                "filters": filter_counts,
                "detailsBefore": before_exp,
                "detailsAfter": after_exp,
                "panelHiddenAfterClick": panel_hidden,
            }

            # 3d. Beyond desktop screenshots + media checks + MP3 exclusivity
            dp.goto(f"{base_url}/beyond.html?lang=en", wait_until="load", timeout=25000)
            dp.locator(".poster-grid").scroll_into_view_if_needed()
            dp.wait_for_function(
                "() => Array.from(document.querySelectorAll('.poster-art img')).every(i => i.complete && i.naturalWidth > 100)",
                timeout=15000,
            )
            dp.evaluate("() => window.scrollTo(0, 0)")
            dp.wait_for_timeout(300)
            dp.screenshot(path=str(EVIDENCE / "beyond-posters_en_1280x800_http.png"))
            results["screenshots"].append("beyond-posters_en_1280x800_http.png")

            dp.locator(".barca-media").scroll_into_view_if_needed()
            dp.wait_for_function(
                "() => { const v = document.querySelector('.dream-video'); const imgs = Array.from(document.querySelectorAll('.barca-img')); return v && v.readyState >= 1 && imgs.every(i => i.complete && i.naturalWidth > 200); }",
                timeout=15000,
            )
            dp.locator(".dream-video-wrap").scroll_into_view_if_needed()
            dp.wait_for_timeout(250)
            dp.screenshot(path=str(EVIDENCE / "beyond-media_en_1280x800_http.png"))
            results["screenshots"].append("beyond-media_en_1280x800_http.png")

            dp.locator(".tracks-grid").scroll_into_view_if_needed()
            dp.wait_for_function(
                "() => Array.from(document.querySelectorAll('audio.track-audio')).every(a => a.readyState >= 1 && isFinite(a.duration))",
                timeout=15000,
            )
            dp.locator(".lyrics-grid").scroll_into_view_if_needed()
            dp.wait_for_timeout(250)
            dp.screenshot(path=str(EVIDENCE / "beyond-audio_en_1280x800_http.png"))
            results["screenshots"].append("beyond-audio_en_1280x800_http.png")

            media_metrics = dp.evaluate("""() => {
                const posters = Array.from(document.querySelectorAll('.poster-art img')).map(i => ({
                    src: i.getAttribute('src'), naturalWidth: i.naturalWidth, naturalHeight: i.naturalHeight
                }));
                const barca = Array.from(document.querySelectorAll('.barca-img')).map(i => ({
                    src: i.getAttribute('src'), naturalWidth: i.naturalWidth, naturalHeight: i.naturalHeight
                }));
                const v = document.querySelector('.dream-video');
                const audios = Array.from(document.querySelectorAll('audio.track-audio')).map(a => ({
                    src: a.getAttribute('src'), duration: Math.round(a.duration * 10) / 10, readyState: a.readyState
                }));
                return {
                    posters,
                    barca,
                    video: v ? { src: v.querySelector('source')?.getAttribute('src'), readyState: v.readyState, width: v.videoWidth, height: v.videoHeight, duration: Math.round(v.duration * 10) / 10 } : null,
                    audios
                };
            }""")
            # Play track 1 then track 2 to test auto-pause mutual exclusivity
            btns = dp.locator(".track-play-btn")
            btns.nth(0).click()
            dp.wait_for_timeout(300)
            t1_playing = dp.evaluate("() => !document.querySelectorAll('audio.track-audio')[0].paused")
            btns.nth(1).click()
            dp.wait_for_timeout(300)
            t_excl = dp.evaluate("""() => {
                const a = document.querySelectorAll('audio.track-audio');
                return { track0PausedAfterTrack1Play: a[0].paused, track1Playing: !a[1].paused };
            }""")
            btns.nth(1).click()
            results["interactions"]["beyondMedia"] = {
                **media_metrics,
                "track0StartedPlaying": t1_playing,
                **t_excl,
            }

            # 3e. Contact page screenshot BEFORE reveal + form/honeypot/reveal tests
            dp.goto(f"{base_url}/contact.html?lang=en", wait_until="load", timeout=25000)
            dp.wait_for_timeout(250)
            initial_html_has_raw_email = dp.evaluate("() => document.body.innerText.includes('@gmail.com')")
            dp.screenshot(path=str(EVIDENCE / "contact_en_1280x800_http.png"))
            results["screenshots"].append("contact_en_1280x800_http.png")

            # Invalid submit
            dp.fill("#sender-name", "A")
            dp.fill("#sender-email", "bad")
            dp.fill("#sender-message", "short")
            dp.click('#contact-form button[type="submit"]')
            dp.wait_for_timeout(80)
            invalid_errors = [
                dp.locator("#error-name").inner_text(),
                dp.locator("#error-email").inner_text(),
                dp.locator("#error-message").inner_text(),
            ]

            # Honeypot triggered
            dp.fill("#sender-name", "Bot")
            dp.fill("#sender-email", "bot@example.com")
            dp.fill("#sender-message", "Automated spam payload check.")
            dp.fill("#hp-website", "https://spam.invalid")
            dp.click('#contact-form button[type="submit"]')
            dp.wait_for_timeout(80)
            honeypot_status = dp.locator("#form-status").inner_text()

            # Valid submit (honeypot cleared)
            dp.fill("#hp-website", "")
            dp.fill("#sender-name", "Test Reviewer")
            dp.fill("#sender-email", "reviewer@kbtu.edu.kz")
            dp.fill("#sender-message", "Checking TSIS portfolio validation flow.")
            dp.click('#contact-form button[type="submit"]')
            dp.wait_for_timeout(80)
            valid_status = dp.locator("#form-status").inner_text()

            # Click reveal email & copy (updates #copy-email-btn text to Copied!)
            dp.click("#reveal-email-btn")
            dp.wait_for_timeout(80)
            revealed_ok = dp.evaluate("""() => {
                const el = document.querySelector('#obf-email a');
                return Boolean(el && document.getElementById('reveal-email-btn').hidden && !document.getElementById('copy-email-btn').hidden && (el.getAttribute('href') || '').startsWith('mailto:'));
            }""")
            dp.click("#copy-email-btn")
            dp.wait_for_timeout(120)
            copy_feedback = dp.locator("#copy-email-btn").inner_text()

            results["interactions"]["contact"] = {
                "rawEmailVisibleOnLoad": initial_html_has_raw_email,
                "invalidFormErrors": invalid_errors,
                "honeypotRejectionStatus": honeypot_status,
                "validFormStatus": valid_status,
                "revealWorked": revealed_ok,
                "copyButtonTextAfterClick": copy_feedback,
            }
            dctx.close()

            # 4. Mobile Screenshots (360x780, 2x DPR) + Mobile Drawer check
            mctx = browser.new_context(viewport={"width": 360, "height": 780}, device_scale_factor=2)
            mp = mctx.new_page()

            mp.goto(f"{base_url}/index.html?lang=kk", wait_until="load", timeout=25000)
            mp.wait_for_timeout(250)
            mp.screenshot(path=str(EVIDENCE / "index_kk_360x780_http.png"))
            results["screenshots"].append("index_kk_360x780_http.png")

            # Mobile drawer open/close check
            mp.click("#menu-toggle")
            mp.wait_for_timeout(80)
            drawer_open = mp.evaluate("() => ({ expanded: document.getElementById('menu-toggle').getAttribute('aria-expanded'), openClass: document.getElementById('main-nav').classList.contains('open') })")
            mp.keyboard.press("Escape")
            mp.wait_for_timeout(80)
            drawer_closed = mp.evaluate("() => ({ expanded: document.getElementById('menu-toggle').getAttribute('aria-expanded'), openClass: document.getElementById('main-nav').classList.contains('open') })")
            results["interactions"]["mobileDrawer"] = {"afterClick": drawer_open, "afterEscape": drawer_closed}

            mp.goto(f"{base_url}/education.html?lang=en", wait_until="load", timeout=25000)
            mp.wait_for_timeout(250)
            mp.screenshot(path=str(EVIDENCE / "education_en_360x780_http.png"))
            results["screenshots"].append("education_en_360x780_http.png")

            mp.goto(f"{base_url}/projects.html?lang=ru", wait_until="load", timeout=25000)
            mp.wait_for_timeout(250)
            mp.screenshot(path=str(EVIDENCE / "projects_ru_360x780_http.png"))
            results["screenshots"].append("projects_ru_360x780_http.png")

            mp.goto(f"{base_url}/beyond.html?lang=en", wait_until="load", timeout=25000)
            mp.locator(".barca-media").scroll_into_view_if_needed()
            mp.wait_for_function(
                "() => Array.from(document.querySelectorAll('.barca-img')).every(i => i.complete && i.naturalWidth > 200)",
                timeout=15000,
            )
            mp.locator(".barca-layout").scroll_into_view_if_needed()
            mp.wait_for_timeout(250)
            mp.screenshot(path=str(EVIDENCE / "beyond_en_360x780_http.png"))
            results["screenshots"].append("beyond_en_360x780_http.png")

            mp.goto(f"{base_url}/contact.html?lang=en", wait_until="load", timeout=25000)
            mp.wait_for_timeout(250)
            mp.screenshot(path=str(EVIDENCE / "contact_en_360x780_http.png"))
            results["screenshots"].append("contact_en_360x780_http.png")
            mctx.close()

            # 5. Render UML Diagrams into submission/evidence/
            uctx = browser.new_context(viewport={"width": 1080, "height": 640}, device_scale_factor=2)
            up = uctx.new_page()
            up.set_content(USE_CASE_HTML, wait_until="load")
            up.locator(".frame").screenshot(path=str(EVIDENCE / "uml_use_case.png"))
            results["screenshots"].append("uml_use_case.png")

            up.set_content(COMPONENT_HTML, wait_until="load")
            up.locator(".frame").screenshot(path=str(EVIDENCE / "uml_component.png"))
            results["screenshots"].append("uml_component.png")
            uctx.close()

            # 6. Single non-bypassing live hosted URL reachability probe (if online)
            lctx = browser.new_context(viewport={"width": 1280, "height": 800})
            lp = lctx.new_page()
            try:
                resp = lp.goto("https://tmrln.freedev.app/", wait_until="domcontentloaded", timeout=15000)
                lp.wait_for_timeout(300)
                info = lp.evaluate("""() => ({
                    title: document.title,
                    hasMain: Boolean(document.getElementById('main')),
                    hasRail: Boolean(document.querySelector('.profile-rail')),
                    bodyLen: document.body ? document.body.innerText.trim().length : 0
                })""")
                results["live_probe"] = {
                    "url": "https://tmrln.freedev.app/",
                    "reachable": True,
                    "status": resp.status if resp else None,
                    "finalUrl": lp.url,
                    **info,
                }
            except Exception as exc:
                results["live_probe"] = {
                    "url": "https://tmrln.freedev.app/",
                    "reachable": False,
                    "error": str(exc).splitlines()[0],
                }
            lctx.close()

            browser.close()
    finally:
        httpd.shutdown()

    (EVIDENCE / "qa_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    http_errs = sum(x["errors"] for x in results["http_matrix"])
    http_ovf = sum(1 for x in results["http_matrix"] if x["overflow"])
    file_errs = sum(x["errors"] for x in results["file_matrix"])
    file_ovf = sum(1 for x in results["file_matrix"] if x["overflow"])
    print(
        f"unittest: {test_summary['count']}/19 OK ({test_summary['reportedTimeSec']}s)\n"
        f"HTTP matrix: {len(results['http_matrix'])} combos -> errors={http_errs}, overflows={http_ovf}\n"
        f"file:// matrix: {len(results['file_matrix'])} combos -> errors={file_errs}, overflows={file_ovf}\n"
        f"Contrast pairs checked: {len(contrast_results)} (all AA normal={all(c['passAANormal'] for c in contrast_results)})\n"
        f"Live probe: {results['live_probe']}\n"
        f"Screenshots captured: {len(results['screenshots'])}"
    )


if __name__ == "__main__":
    main()
