import base64
import html
import json
import re
from pathlib import Path

import pymupdf as fitz
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
SUBMISSION = ROOT / "submission"
EVIDENCE = SUBMISSION / "evidence"
AUDITED_SHORT_SHA = "2d5082b"
AUDITED_FULL_SHA = "2d5082bdc08ce4d9b31cbe750e8f27cea05cb0a3"


def img_data_uri(path: Path) -> str:
    ext = path.suffix.lower().lstrip(".")
    mime = "png" if ext == "png" else "jpeg"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/{mime};base64,{b64}"


def compute_i18n_domain_counts() -> list[tuple[str, int]]:
    raw = (ROOT / "js" / "i18n.js").read_text(encoding="utf-8").strip()
    body = re.sub(r"^window\.WORKBENCH_I18N\s*=\s*", "", raw)
    body = re.sub(r";\s*$", "", body)
    data = json.loads(re.sub(r'(?m)^(\s*)([a-zA-Z0-9_]+):', r'\1"\2":', body))
    en_keys = list(data["en"].keys())
    groups = {
        "Global Shell, Nav, Titles & Meta": 0,
        "Media Alt Texts & Sticky Profile Rail": 0,
        "Home Page (Intro, Currently & Path)": 0,
        "Education Timeline & 6 KBTU Courses": 0,
        "Projects Filter & 5 Technical Cards": 0,
        "Beyond Code (Posters, Video, Barça, Audio, Milestones)": 0,
        "Contact Form, Validation Errors & Privacy": 0,
    }
    for k in en_keys:
        if k.startswith(("site_", "skip_", "nav_", "lang_", "menu_", "footer_", "title_", "desc_")):
            groups["Global Shell, Nav, Titles & Meta"] += 1
        elif k.startswith(("alt_", "rail_")):
            groups["Media Alt Texts & Sticky Profile Rail"] += 1
        elif k.startswith(("home_", "curr_", "yr_child", "yr_hs", "yr_uni", "yr_recent", "htl_")):
            groups["Home Page (Intro, Currently & Path)"] += 1
        elif k.startswith(("edu_", "tl_", "yr_", "subj_")):
            groups["Education Timeline & 6 KBTU Courses"] += 1
        elif k.startswith(("proj_", "filter_")):
            groups["Projects Filter & 5 Technical Cards"] += 1
        elif k.startswith(("beyond_", "anime_", "poster_", "dream_", "barca_", "gym_", "music_", "lyric_", "track_", "ach_")):
            groups["Beyond Code (Posters, Video, Barça, Audio, Milestones)"] += 1
        elif k.startswith(("contact_", "privacy_", "form_", "err_")):
            groups["Contact Form, Validation Errors & Privacy"] += 1
        else:
            groups["Global Shell, Nav, Titles & Meta"] += 1
    assert sum(groups.values()) == len(en_keys) == len(data["ru"]) == len(data["kk"]) == 249
    return list(groups.items())


SITEMAP_SVG = """
<figure class="figure-box">
  <svg viewBox="0 0 920 205" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <marker id="sm-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#004D98"/>
      </marker>
    </defs>
    <rect x="330" y="10" width="260" height="44" rx="5" fill="#141413"/>
    <text x="460" y="29" text-anchor="middle" font-size="11" font-weight="700" fill="#F8F6F0">https://tmrln.freedev.app/</text>
    <text x="460" y="44" text-anchor="middle" font-size="9" fill="#D9D4C7">Shared Header · ?lang=kk|ru|en · Sticky Avatar Rail</text>

    <line x1="460" y1="54" x2="460" y2="74" stroke="#004D98" stroke-width="1.8"/>
    <line x1="94" y1="74" x2="826" y2="74" stroke="#004D98" stroke-width="1.8"/>
    <line x1="94" y1="74" x2="94" y2="92" stroke="#004D98" stroke-width="1.6" marker-end="url(#sm-arr)"/>
    <line x1="277" y1="74" x2="277" y2="92" stroke="#004D98" stroke-width="1.6" marker-end="url(#sm-arr)"/>
    <line x1="460" y1="74" x2="460" y2="92" stroke="#004D98" stroke-width="1.6" marker-end="url(#sm-arr)"/>
    <line x1="643" y1="74" x2="643" y2="92" stroke="#004D98" stroke-width="1.6" marker-end="url(#sm-arr)"/>
    <line x1="826" y1="74" x2="826" y2="92" stroke="#004D98" stroke-width="1.6" marker-end="url(#sm-arr)"/>

    <g font-size="9.5" text-anchor="middle">
      <rect x="14" y="96" width="160" height="96" rx="4" fill="#FFFFFF" stroke="#004D98" stroke-width="1.6"/>
      <text x="94" y="114" font-weight="700" fill="#004D98">index.html</text>
      <text x="94" y="130" fill="#524E47" font-size="8.5">Origin Intro (Ashybulak)</text>
      <text x="94" y="144" fill="#524E47" font-size="8.5">Currently 2x2 Notebook</text>
      <text x="94" y="158" fill="#524E47" font-size="8.5">Short Career Path</text>
      <text x="94" y="176" fill="#A50044" font-size="8" font-weight="700">Mihail Eric + Karpathy</text>

      <rect x="197" y="96" width="160" height="96" rx="4" fill="#FFFFFF" stroke="#141413" stroke-width="1.4"/>
      <text x="277" y="114" font-weight="700" fill="#141413">education.html</text>
      <text x="277" y="130" fill="#524E47" font-size="8.5">6-Stage Full Timeline</text>
      <text x="277" y="144" fill="#524E47" font-size="8.5">School #125 &amp; KBTU Links</text>
      <text x="277" y="158" fill="#524E47" font-size="8.5">6 KBTU Course Cards</text>
      <text x="277" y="176" fill="#004D98" font-size="8" font-weight="700">120 ENT Milestone</text>

      <rect x="380" y="96" width="160" height="96" rx="4" fill="#FFFFFF" stroke="#141413" stroke-width="1.4"/>
      <text x="460" y="114" font-weight="700" fill="#141413">projects.html</text>
      <text x="460" y="130" fill="#524E47" font-size="8.5">5 Category Filter Tabs</text>
      <text x="460" y="144" fill="#524E47" font-size="8.5">Expandable Arch Notes</text>
      <text x="460" y="158" fill="#524E47" font-size="8.5">3 Verified GitHub Links</text>
      <text x="460" y="176" fill="#A50044" font-size="8" font-weight="700">Lex Fridman Grouping</text>

      <rect x="563" y="96" width="160" height="96" rx="4" fill="#FFFFFF" stroke="#141413" stroke-width="1.4"/>
      <text x="643" y="114" font-weight="700" fill="#141413">beyond.html</text>
      <text x="643" y="130" fill="#524E47" font-size="8.5">4 Posters + 1,840+ Counter</text>
      <text x="643" y="144" fill="#524E47" font-size="8.5">30-Yr Dream AI MP4 Video</text>
      <text x="643" y="158" fill="#524E47" font-size="8.5">Barça/Messi + 2 MP3s</text>
      <text x="643" y="176" fill="#004D98" font-size="8" font-weight="700">Personal Editorial Zine</text>

      <rect x="746" y="96" width="160" height="96" rx="4" fill="#FFFFFF" stroke="#A50044" stroke-width="1.6"/>
      <text x="826" y="114" font-weight="700" fill="#A50044">contact.html</text>
      <text x="826" y="130" fill="#524E47" font-size="8.5">fromCharCode Email</text>
      <text x="826" y="144" fill="#524E47" font-size="8.5">Offline Copy Fallback</text>
      <text x="826" y="158" fill="#524E47" font-size="8.5">#hp-website Honeypot</text>
      <text x="826" y="176" fill="#A50044" font-size="8" font-weight="700">Privacy &amp; Ethics Matrix</text>
    </g>
  </svg>
  <figcaption>Figure 1 — Five-Page Sitemap &amp; Shared Cross-Page Localization Routing (?lang=kk|ru|en)</figcaption>
</figure>
"""


WIREFRAMES_SVG = """
<div class="wireframe-grid">
  <figure class="wireframe-box">
    <svg viewBox="0 0 540 295" xmlns="http://www.w3.org/2000/svg">
      <rect x="4" y="4" width="532" height="287" rx="6" fill="#FFFFFF" stroke="#141413" stroke-width="1.6"/>
      <rect x="4" y="4" width="266" height="6" rx="2" fill="#004D98"/>
      <rect x="270" y="4" width="266" height="6" rx="2" fill="#A50044"/>
      <rect x="16" y="18" width="508" height="32" rx="4" fill="#F8F6F0" stroke="#D9D4C7"/>
      <rect x="26" y="24" width="22" height="20" rx="3" fill="#141413"/>
      <text x="37" y="38" text-anchor="middle" font-size="8.5" font-weight="700" fill="#FFFFFF">TI</text>
      <text x="58" y="37" font-size="9.5" font-weight="700" fill="#141413">Temirlan Islam</text>
      <text x="270" y="37" text-anchor="middle" font-size="8.5" fill="#524E47">Home · Education · Projects · Beyond · Contact</text>
      <rect x="436" y="23" width="78" height="21" rx="3" fill="#FFFFFF" stroke="#004D98"/>
      <text x="475" y="37" text-anchor="middle" font-size="8" font-weight="700" fill="#004D98">ҚАЗ | РУС | ENG</text>
      <rect x="16" y="58" width="136" height="200" rx="4" fill="#FFFFFF" stroke="#004D98" stroke-width="1.4"/>
      <circle cx="84" cy="90" r="22" fill="#F8F6F0" stroke="#141413" stroke-width="1.4"/>
      <text x="84" y="93" text-anchor="middle" font-size="8" fill="#524E47">avatar.jpg</text>
      <rect x="34" y="120" width="100" height="9" rx="2" fill="#141413"/>
      <rect x="28" y="135" width="112" height="7" rx="2" fill="#D9D4C7"/>
      <line x1="26" y1="150" x2="142" y2="150" stroke="#D9D4C7"/>
      <rect x="28" y="158" width="90" height="8" rx="2" fill="#F9EAF0"/>
      <rect x="28" y="172" width="108" height="12" rx="2" fill="#F8F6F0"/>
      <rect x="28" y="192" width="90" height="8" rx="2" fill="#F9EAF0"/>
      <rect x="28" y="206" width="108" height="12" rx="2" fill="#F8F6F0"/>
      <text x="84" y="244" text-anchor="middle" font-size="8" fill="#004D98">GitHub · LinkedIn · Contact</text>
      <rect x="164" y="58" width="360" height="68" rx="4" fill="#F8F6F0" stroke="#D9D4C7"/>
      <text x="176" y="75" font-size="8.5" font-weight="700" fill="#004D98">HERO INTRO &amp; ACTION LINKS</text>
      <rect x="176" y="83" width="320" height="11" rx="2" fill="#141413"/>
      <rect x="176" y="100" width="240" height="8" rx="2" fill="#D9D4C7"/>
      <rect x="164" y="134" width="360" height="58" rx="4" fill="#FFFFFF" stroke="#D9D4C7"/>
      <text x="176" y="150" font-size="8.5" font-weight="700" fill="#141413">CURRENTLY NOTEBOOK (2x2 GRID)</text>
      <rect x="176" y="158" width="162" height="24" rx="2" fill="#F8F6F0" stroke="#D9D4C7"/>
      <rect x="348" y="158" width="162" height="24" rx="2" fill="#F8F6F0" stroke="#D9D4C7"/>
      <rect x="164" y="200" width="360" height="58" rx="4" fill="#FFFFFF" stroke="#D9D4C7"/>
      <text x="176" y="216" font-size="8.5" font-weight="700" fill="#141413">KARPATHY VERTICAL TIMELINE</text>
      <line x1="214" y1="224" x2="214" y2="250" stroke="#D9D4C7" stroke-width="1.5"/>
      <circle cx="214" cy="230" r="3" fill="#004D98"/>
      <circle cx="214" cy="244" r="3" fill="#A50044"/>
      <rect x="226" y="226" width="260" height="8" rx="2" fill="#F8F6F0"/>
      <rect x="226" y="240" width="230" height="8" rx="2" fill="#F8F6F0"/>
      <rect x="16" y="266" width="508" height="18" rx="3" fill="#F8F6F0" stroke="#D9D4C7"/>
      <text x="270" y="278" text-anchor="middle" font-size="7.8" fill="#524E47">Footer · GitHub · LinkedIn · Kazakh · Russian · English</text>
    </svg>
    <figcaption>Figure 2A — Low-Fidelity Desktop Wireframe (1280px): Sticky Left Profile Rail + Editorial Main Column</figcaption>
  </figure>

  <figure class="wireframe-box">
    <svg viewBox="0 0 210 295" xmlns="http://www.w3.org/2000/svg">
      <rect x="6" y="4" width="198" height="287" rx="10" fill="#FFFFFF" stroke="#141413" stroke-width="1.6"/>
      <rect x="14" y="14" width="182" height="30" rx="4" fill="#F8F6F0" stroke="#D9D4C7"/>
      <text x="22" y="32" font-size="8" font-weight="700" fill="#141413">TI Temirlan</text>
      <rect x="90" y="20" width="66" height="19" rx="3" fill="#FFFFFF" stroke="#004D98"/>
      <text x="123" y="33" text-anchor="middle" font-size="6.8" font-weight="700" fill="#004D98">ҚАЗ|РУС|ENG</text>
      <rect x="164" y="20" width="22" height="19" rx="3" fill="#FFFFFF" stroke="#141413"/>
      <line x1="169" y1="26" x2="181" y2="26" stroke="#141413" stroke-width="1.3"/>
      <line x1="169" y1="30" x2="181" y2="30" stroke="#141413" stroke-width="1.3"/>
      <line x1="169" y1="34" x2="181" y2="34" stroke="#141413" stroke-width="1.3"/>
      <rect x="14" y="52" width="182" height="86" rx="4" fill="#FFFFFF" stroke="#004D98" stroke-width="1.3"/>
      <circle cx="44" cy="78" r="15" fill="#F8F6F0" stroke="#141413"/>
      <rect x="68" y="67" width="110" height="8" rx="2" fill="#141413"/>
      <rect x="68" y="80" width="90" height="6" rx="2" fill="#D9D4C7"/>
      <rect x="24" y="104" width="162" height="24" rx="2" fill="#F8F6F0"/>
      <rect x="14" y="146" width="182" height="60" rx="4" fill="#F8F6F0" stroke="#D9D4C7"/>
      <text x="105" y="164" text-anchor="middle" font-size="7.8" font-weight="700" fill="#141413">1-COLUMN STACKED CONTENT</text>
      <rect x="24" y="172" width="162" height="24" rx="2" fill="#FFFFFF" stroke="#D9D4C7"/>
      <rect x="14" y="214" width="182" height="46" rx="4" fill="#FFFFFF" stroke="#D9D4C7"/>
      <text x="105" y="238" text-anchor="middle" font-size="7.8" fill="#524E47">Filters / Cards / Media (1 col)</text>
      <rect x="14" y="266" width="182" height="17" rx="3" fill="#F8F6F0" stroke="#D9D4C7"/>
      <text x="105" y="277" text-anchor="middle" font-size="7.3" fill="#524E47">Footer (0px Horizontal Overflow)</text>
    </svg>
    <figcaption>Figure 2B — Mobile Wireframe (360px)</figcaption>
  </figure>
</div>
"""


SHARED_CSS = """
@page {
  size: A4;
  margin: 13mm 12.5mm 14mm 12.5mm;
}
* { box-sizing: border-box; }
body {
  font-family: "Golos Text", "Segoe UI", Arial, sans-serif;
  font-size: 9.1pt;
  line-height: 1.44;
  color: #141413;
  background: #ffffff;
  margin: 0;
}
h1, h2, h3, h4 {
  font-family: "Bitter", Georgia, serif;
  color: #141413;
  margin-top: 0;
  break-after: avoid;
}
h1 { font-size: 19pt; line-height: 1.18; margin-bottom: 6px; }
h2 {
  font-size: 11.8pt;
  margin: 13px 0 6px 0;
  padding: 4.5px 10px;
  background: #F8F6F0;
  border-left: 4px solid #004D98;
  border-bottom: 1px solid #D9D4C7;
}
h3 { font-size: 9.8pt; margin: 8px 0 4px 0; color: #004D98; }
p { margin: 0 0 6px 0; }
ul, ol { margin: 3px 0 7px 17px; padding: 0; }
li { margin-bottom: 2.5px; }
code {
  font-family: "JetBrains Mono", Consolas, monospace;
  font-variant-ligatures: none;
  font-size: 7.8pt;
  background: #F8F6F0;
  border: 1px solid #E3DED2;
  padding: 0.5px 3.5px;
  border-radius: 3px;
}
pre {
  font-family: "JetBrains Mono", Consolas, monospace;
  font-variant-ligatures: none;
  font-size: 7.2pt;
  line-height: 1.32;
  background: #F8F6F0;
  border: 1px solid #D9D4C7;
  border-radius: 4px;
  padding: 6.5px 8.5px;
  white-space: pre-wrap;
  word-break: break-word;
  margin: 4px 0 8px 0;
  break-inside: avoid;
}
.appendix-pre {
  font-size: 5.1pt;
  line-height: 1.09;
  padding: 3.5px 5.5px;
  margin: 2px 0 4px 0;
  break-inside: auto;
}
.top-stripe {
  height: 5px;
  width: 100%;
  background: linear-gradient(90deg, #004D98 0%, #004D98 50%, #A50044 50%, #A50044 100%);
  margin-bottom: 12px;
  border-radius: 2px;
}
.cover-hero {
  background: #F8F6F0;
  border: 1.5px solid #141413;
  border-radius: 6px;
  padding: 16px 18px;
  margin-bottom: 10px;
  break-inside: avoid;
}
.kicker {
  display: inline-block;
  font-family: "JetBrains Mono", monospace;
  font-size: 7.4pt;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: #A50044;
  background: #F9EAF0;
  border: 1px solid rgba(165, 0, 68, 0.35);
  padding: 2px 8px;
  border-radius: 3px;
  margin-bottom: 7px;
}
.meta-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 5px 14px;
  margin-top: 10px;
  padding-top: 9px;
  border-top: 1px solid #D9D4C7;
  font-size: 8.4pt;
}
.meta-item strong { color: #004D98; }
.kpi-strip {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 8px;
  margin-bottom: 10px;
  break-inside: avoid;
}
.kpi-box {
  background: #FFFFFF;
  border: 1px solid #D9D4C7;
  border-top: 3px solid #004D98;
  border-radius: 4px;
  padding: 6.5px 5px;
  text-align: center;
}
.kpi-box--garnet { border-top-color: #A50044; }
.kpi-num {
  display: block;
  font-family: "Bitter", Georgia, serif;
  font-size: 12.2pt;
  font-weight: 800;
  color: #141413;
}
.kpi-lbl {
  font-family: "JetBrains Mono", monospace;
  font-size: 6.6pt;
  color: #524E47;
}
.toc-card {
  background: #FFFFFF;
  border: 1px solid #141413;
  border-radius: 5px;
  padding: 10px 12px;
  break-inside: avoid;
}
table {
  width: 100%;
  border-collapse: collapse;
  margin: 4px 0 8px 0;
  font-size: 7.9pt;
}
thead { display: table-header-group; }
tr { break-inside: avoid; }
th {
  background: #141413;
  color: #F8F6F0;
  text-align: left;
  font-weight: 700;
  padding: 4px 6px;
  border: 1px solid #141413;
}
th code {
  background: #2B2A27;
  color: #F8F6F0;
  border-color: #524E47;
}
td {
  padding: 3.5px 5.5px;
  border: 1px solid #D9D4C7;
  vertical-align: top;
}
tbody tr:nth-child(even) { background: #FAF9F5; }
.card {
  background: #FFFFFF;
  border: 1px solid #D9D4C7;
  border-left: 3px solid #004D98;
  border-radius: 4px;
  padding: 7px 9.5px;
  margin-bottom: 6px;
  break-inside: avoid;
}
.card--garnet { border-left-color: #A50044; }
.grid-2 {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
  margin-bottom: 6px;
}
.figure-box {
  margin: 5px 0 8px 0;
  padding: 6px;
  background: #F8F6F0;
  border: 1px solid #D9D4C7;
  border-radius: 5px;
  break-inside: avoid;
}
.figure-box img, .figure-box svg {
  display: block;
  width: 100%;
  height: auto;
  border: 1px solid #D9D4C7;
  border-radius: 3px;
  background: #FFFFFF;
}
.figure-box figcaption {
  margin-top: 4px;
  font-family: "JetBrains Mono", monospace;
  font-size: 7pt;
  color: #524E47;
  text-align: center;
}
.wireframe-grid {
  display: grid;
  grid-template-columns: 2.35fr 1fr;
  gap: 8px;
  margin: 5px 0 8px 0;
  break-inside: avoid;
}
.wireframe-box {
  margin: 0;
  padding: 5.5px;
  background: #F8F6F0;
  border: 1px solid #D9D4C7;
  border-radius: 4px;
}
.wireframe-box svg { display: block; width: 100%; height: auto; }
.wireframe-box figcaption {
  margin-top: 3.5px;
  font-family: "JetBrains Mono", monospace;
  font-size: 6.8pt;
  color: #524E47;
  text-align: center;
}
.shot-grid-desk {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
  margin: 5px 0 8px 0;
}
.shot-grid-mob {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 6px;
  margin: 5px 0 8px 0;
  break-inside: avoid;
}
.shot-card {
  margin: 0;
  padding: 4.5px;
  background: #F8F6F0;
  border: 1px solid #D9D4C7;
  border-radius: 4px;
  break-inside: avoid;
}
.shot-card img {
  display: block;
  width: 100%;
  height: auto;
  border: 1px solid #141413;
  border-radius: 2px;
}
.shot-card figcaption {
  margin-top: 3px;
  font-family: "JetBrains Mono", monospace;
  font-size: 6.4pt;
  color: #141413;
  text-align: center;
  overflow-wrap: anywhere;
}
.shot-grid-mob .shot-card figcaption {
  font-size: 5.7pt;
  line-height: 1.25;
}
.reflection-box {
  background: #F8F6F0;
  border: 1.5px solid #141413;
  border-top: 4px solid #A50044;
  border-radius: 5px;
  padding: 10px 12px;
  margin-top: 7px;
  break-inside: avoid;
}
.reflection-box p { font-size: 8.8pt; line-height: 1.46; margin-bottom: 5px; }
.reflection-meta {
  font-family: "JetBrains Mono", monospace;
  font-size: 7.3pt;
  color: #004D98;
  font-weight: 700;
  margin-top: 3px;
}
.tag {
  display: inline-block;
  font-family: "JetBrains Mono", monospace;
  font-size: 6.8pt;
  font-weight: 700;
  padding: 1px 4.5px;
  border-radius: 3px;
  border: 1px solid #8CC6A0;
  color: #1D5E34;
  background: #E7F4EC;
}
.tag--cor { color: #8A5200; background: #FDF3DF; border-color: #DFBA74; }
.tag--rej { color: #A50044; background: #F9EAF0; border-color: #D98FA8; }
.qa-matrix { font-size: 7.1pt; }
.qa-matrix td, .qa-matrix th { padding: 2.3px 4.5px; }
.ex-card {
  border: 1px solid #141413;
  border-radius: 5px;
  margin-bottom: 8px;
  overflow: hidden;
  break-inside: avoid;
}
.ex-head {
  background: #141413;
  color: #F8F6F0;
  padding: 5px 9px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  font-size: 8.5pt;
  font-weight: 700;
}
.ex-head span {
  font-family: "JetBrains Mono", monospace;
  font-size: 7.1pt;
  color: #D9D4C7;
  font-weight: 400;
  white-space: nowrap;
}
.ex-table { margin: 0; font-size: 7.8pt; }
.ex-table td { border-left: none; border-right: none; padding: 3px 6px; }
.ex-table tr:last-child td { border-bottom: none; }
.ex-label { width: 118px; font-weight: 700; color: #004D98; background: #F8F6F0 !important; }
.page-break { page-break-before: always; break-before: page; }
"""


REFLECTION_PARAGRAPHS = [
    (
        "Designing and auditing this five-page portfolio at https://tmrln.freedev.app for Software Engineering TSIS #01 "
        "demonstrated how much rigorous software verification differs from accepting an initial AI-generated layout. From the "
        "opening specification, my goal was to unify Mihail Eric's sticky two-column profile rail, Lex Fridman's uncluttered "
        "topic grouping, and Andrej Karpathy's chronological vertical timeline in an understated paper-and-Blaugrana editorial "
        "style. Every generated draft underwent line-by-line factual and browser checks. Early drafts merged Zhambyl Region with "
        "Ashybulak (Pioneer) into a single label, relied on synthetic audio placeholders, and referenced external SVG symbols that "
        "Chromium blocked via CORS whenever the pages opened directly from disk over file://."
    ),
    (
        "Across three agile iterations, AI drafts served solely as editable starting points while all content, media assets, and "
        "scope boundaries remained under manual ownership. I replaced every placeholder with verified local assets: a circular "
        "portrait cropped cleanly across all five pages, two AI-assisted MP3 recordings wired into custom HTML5 audio players "
        "with hand-corrected English and Russian verses, four lazy-loaded anime and film posters beneath a trilingual section on "
        "Japanese culture, an AI concept video (dream-demo.mp4) previewing my 30-year virtual-world goal, FC Barcelona and "
        "Lionel Messi visual references, and verified repository links to my Unity 2D, Angular/Django, and Flutter projects "
        "alongside School #125 and KBTU. Deliberate subtraction mattered equally: after prototyping an interactive 4-Asyk game "
        "in Sprint 2, I removed it cleanly across HTML, CSS, SVG sprites, UML diagrams, and tests to preserve editorial calm."
    ),
    (
        "Our final audit turned verification into measurable, reproducible evidence rather than broad claims. Every build runs "
        "against tests/test_site.py, whose 19 unittest checks verify UTF-8 encoding, semantic landmarks, relative paths, zero "
        "mixed content, 100% key parity across 249 English, Russian, and Kazakh strings, all nine Kazakh Cyrillic glyphs, regex "
        "guards blocking phone numbers, addresses, IINs, and GPA, and zero-robotics rules. In Playwright Chromium, we expanded "
        "browser testing across all 30 HTTP desktop/mobile combinations plus all 15 direct file:// combinations and verified live "
        "language switching, project filters, expandable architecture notes, MP3 mutual exclusivity, honeypot rejection, email "
        "reveal/copy, and a programmatic contrast audit across 13 palette pairs (minimum 6.73:1)."
    ),
    (
        "Several clear boundaries and limitations remain documented rather than hidden: InfinityFree's zero-backend static hosting "
        "validates contact fields and the #hp-website honeypot locally without server-side mail delivery; remote Google Fonts fall "
        "back to system fonts offline; InfinityFree's default index2.html placeholder still appears in htdocs/ alongside index.html "
        "and needs cleanup; and accessibility checks rely on automated contrast, semantic, ARIA, and keyboard inspection rather than "
        "a full manual screen-reader WCAG 2.1 AA audit. Next, I plan to remove index2.html from hosting and incorporate Uali "
        "Nurlybek's peer review feedback alongside a minimal serverless mail endpoint."
    ),
]


def build_report_html(qa: dict) -> str:
    word_count = len(" ".join(REFLECTION_PARAGRAPHS).split())
    assert 400 <= word_count <= 600, f"Reflection word count {word_count} outside [400, 600]"
    print(f"[CHECK] Reflection exact word count: {word_count} words (strict target: 400-600)")

    test_txt = html.escape((EVIDENCE / "test_site_output.txt").read_text(encoding="utf-8").strip())
    uc_mmd = html.escape((ROOT / "docs" / "diagrams" / "use_case.mmd").read_text(encoding="utf-8").strip())
    comp_mmd = html.escape((ROOT / "docs" / "diagrams" / "component.mmd").read_text(encoding="utf-8").strip())
    uc_puml = html.escape((ROOT / "docs" / "diagrams" / "use_case.puml").read_text(encoding="utf-8").strip())
    comp_puml = html.escape((ROOT / "docs" / "diagrams" / "component.puml").read_text(encoding="utf-8").strip())
    domain_rows = compute_i18n_domain_counts()

    domain_table_rows = "\n".join(
        f"<tr><td><strong>{html.escape(name)}</strong></td><td><code>{cnt}</code> keys × 3</td><td><code>{cnt * 3}</code> strings · 100% EN/RU/KK parity</td></tr>"
        for name, cnt in domain_rows
    )

    contrast_rows = "\n".join(
        f"<tr><td><strong>{html.escape(c['pair'])}</strong></td>"
        f"<td><code>{c['fgToken']}</code> ({c['fgHex']}) on <code>{c['bgToken']}</code> ({c['bgHex']})</td>"
        f"<td><strong>{c['ratio']:.2f}:1</strong></td>"
        f"<td><span class=\"tag\">AA ({'AAA' if c['passAAANormal'] else 'AA'})</span></td>"
        f"<td>{html.escape(c['usage'])}</td></tr>"
        for c in qa["contrast"]
    )

    http_rows = []
    for item in qa["http_matrix"]:
        vp_lbl = "Desktop 1280×800" if item["viewport"] == "desktop" else "Mobile 360×780"
        http_rows.append(
            f"<tr><td>HTTP · {vp_lbl}</td><td><code>{item['page']}</code></td><td><code>{item['lang'].upper()}</code></td>"
            f"<td>{item['scrollWidth']} / {item['innerWidth']}px (0px ovf)</td>"
            f"<td>{item['errors']}</td><td>{'OK' if item['avatarOk'] and item['landmarksOk'] else 'ERR'}</td>"
            f"<td><span class=\"tag\">PASS</span></td></tr>"
        )
    file_rows = []
    for item in qa["file_matrix"]:
        file_rows.append(
            f"<tr><td>Direct <code>file://</code> · 1280×800</td><td><code>{item['page']}</code></td><td><code>{item['lang'].upper()}</code></td>"
            f"<td>{item['scrollWidth']} / {item['innerWidth']}px (0px ovf)</td>"
            f"<td>{item['errors']}</td><td>{item['inlineSymbols']} SVG sym</td>"
            f"<td><span class=\"tag\">PASS</span></td></tr>"
        )

    uc_img = img_data_uri(EVIDENCE / "uml_use_case.png")
    comp_img = img_data_uri(EVIDENCE / "uml_component.png")
    host_img = img_data_uri(EVIDENCE / "deployment_infinityfree_filemanager.png")

    desk_home = img_data_uri(EVIDENCE / "index_en_1280x800_http.png")
    desk_edu = img_data_uri(EVIDENCE / "education_en_1280x800_http.png")
    desk_proj = img_data_uri(EVIDENCE / "projects_en_1280x800_http.png")
    desk_beyond_top = img_data_uri(EVIDENCE / "beyond-posters_en_1280x800_http.png")
    desk_beyond_media = img_data_uri(EVIDENCE / "beyond-media_en_1280x800_http.png")
    desk_beyond_audio = img_data_uri(EVIDENCE / "beyond-audio_en_1280x800_http.png")
    desk_contact = img_data_uri(EVIDENCE / "contact_en_1280x800_http.png")
    file_home_kk = img_data_uri(EVIDENCE / "index_kk_1280x800_file.png")

    mob_home = img_data_uri(EVIDENCE / "index_kk_360x780_http.png")
    mob_edu = img_data_uri(EVIDENCE / "education_en_360x780_http.png")
    mob_proj = img_data_uri(EVIDENCE / "projects_ru_360x780_http.png")
    mob_beyond = img_data_uri(EVIDENCE / "beyond_en_360x780_http.png")
    mob_contact = img_data_uri(EVIDENCE / "contact_en_360x780_http.png")

    ix = qa["interactions"]
    proj_f = ix["projects"]["filters"]
    bm = ix["beyondMedia"]
    cnt = ix["contact"]
    lp = qa["live_probe"]

    reflection_html = "\n".join(f"<p>{html.escape(p)}</p>" for p in REFLECTION_PARAGRAPHS)
    unittest_time = qa["unittest"]["reportedTimeSec"]

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>TSIS #01 Engineering Report — Islam Temirlan (24B031046)</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bitter:wght@600;700;800&family=Golos+Text:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
<style>{SHARED_CSS}</style>
</head>
<body>
  <!-- ======================== COVER PAGE & TOC ======================== -->
  <div class="top-stripe"></div>
  <section class="cover-hero">
    <span class="kicker">KAZAKH-BRITISH TECHNICAL UNIVERSITY · SITE · SOFTWARE ENGINEERING · TSIS #01</span>
    <h1>Editorial Student Workbench — Software Engineering Report (T1–T8)</h1>
    <p style="font-size:9.6pt; color:#524E47; margin-bottom:0;">Zero-dependency, 5-page trilingual (Kazakh, Russian, English) personal portfolio synthesizing Mihail Eric's sticky two-column identity rail, Lex Fridman's clean topic grouping, and Andrej Karpathy's chronological vertical timeline — deployed over HTTPS on InfinityFree and portable offline over <code>file://</code>.</p>
    <div class="meta-grid">
      <div class="meta-item"><strong>Student Name:</strong> Islam Temirlan (Қазақша: Ислам Темірлан)</div>
      <div class="meta-item"><strong>Student ID:</strong> <code>24B031046</code> <em>(submission docs only; absent from web files)</em></div>
      <div class="meta-item"><strong>University &amp; School:</strong> KBTU · School of Information Technology and Engineering (SITE)</div>
      <div class="meta-item"><strong>Program &amp; Cohort:</strong> B.Sc. Information Systems · 3rd Year (Cohort 2024–2028)</div>
      <div class="meta-item"><strong>Course / Assignment:</strong> Software Engineering — TSIS #01</div>
      <div class="meta-item"><strong>Live HTTPS URL:</strong> <code>https://tmrln.freedev.app</code> (HTTP {lp.get('status')} verified)</div>
      <div class="meta-item"><strong>GitHub Repository:</strong> <code>https://github.com/temirlan-islam/TSIS</code></div>
      <div class="meta-item"><strong>Audited Site Commit:</strong> <code>main</code> · <code>{AUDITED_SHORT_SHA}</code> (<code>{AUDITED_FULL_SHA}</code>)</div>
      <div class="meta-item"><strong>Submission Date:</strong> December 06, 2026</div>
    </div>
  </section>

  <div class="kpi-strip">
    <div class="kpi-box"><span class="kpi-num">5 Pages</span><span class="kpi-lbl">Semantic HTML5 + Rail</span></div>
    <div class="kpi-box kpi-box--garnet"><span class="kpi-num">249 × 3</span><span class="kpi-lbl">KK / RU / EN Parity</span></div>
    <div class="kpi-box"><span class="kpi-num">19 / 19</span><span class="kpi-lbl">unittest ({unittest_time:.3f}s)</span></div>
    <div class="kpi-box kpi-box--garnet"><span class="kpi-num">30 + 15</span><span class="kpi-lbl">HTTP + file:// Matrix</span></div>
    <div class="kpi-box"><span class="kpi-num">0 Errors</span><span class="kpi-lbl">0px Ovf · Contrast Audited</span></div>
  </div>

  <div class="toc-card">
    <h3 style="margin-top:0; color:#141413;">Table of Contents</h3>
    <table style="margin-bottom:0;">
      <thead><tr><th style="width:90px;">Section</th><th style="width:230px;">Engineering Deliverable</th><th>Contents &amp; Verification Scope</th></tr></thead>
      <tbody>
        <tr><td><strong>Cover &amp; TOC</strong></td><td>Document Identity &amp; KPIs</td><td>KBTU SITE metadata, Student ID <code>24B031046</code>, live URL, audited site SHA <code>{AUDITED_SHORT_SHA}</code>.</td></tr>
        <tr><td><strong>T1</strong></td><td>Requirements Baseline &amp; Agile Plan</td><td>3 Personas, Scope/Exclusions, Risk Register, <code>FR-01..FR-10</code>, <code>NFR-01..NFR-08</code>, <code>US-01..US-06</code>, 3 Sprints, 5 Checkpoints.</td></tr>
        <tr><td><strong>T2</strong></td><td>Content, Privacy &amp; Ethical Review</td><td>249-key trilingual inventory, Public/Private/Omitted classification, Copyright matrix, Ethics &amp; Contact security.</td></tr>
        <tr><td><strong>T3</strong></td><td>Software Design &amp; UML Models</td><td>5-page Sitemap SVG, Desktop/Mobile Wireframes, Use Case &amp; Component UML diagrams, 3 Trade-offs, Licenses.</td></tr>
        <tr><td><strong>T4 &amp; T5</strong></td><td>Implementation &amp; Multilingual UX</td><td>Repository structure, <code>README.md</code> &amp; <code>AGENTS.md</code> conventions, Kazakh Cyrillic glyph &amp; 360px wrapping proof.</td></tr>
        <tr><td><strong>T6</strong></td><td>Testing, Contrast &amp; Peer Review</td><td>Traceability Matrix, Verbatim <code>test_site.py</code> output, 13-pair Contrast Audit, 30 HTTP + 15 <code>file://</code> QA, User-Reported Peer Log.</td></tr>
        <tr><td><strong>T7</strong></td><td>AI Workflow &amp; Agentic Review</td><td>Selected prompt/response excerpts (6 phases) &amp; 3 Accepted / 1 Corrected / 1 Rejected code review decisions.</td></tr>
        <tr><td><strong>T8</strong></td><td>Deployment, Captures &amp; Reflection</td><td><code>tmrln.freedev.app</code> File Manager proof, 13 genuine browser captures, 400–600w Engineering Reflection.</td></tr>
        <tr><td><strong>Appendix A</strong></td><td>Verbatim UML Sources</td><td>Complete Mermaid (<code>.mmd</code>) and PlantUML (<code>.puml</code>) listings from <code>docs/diagrams/</code>.</td></tr>
      </tbody>
    </table>
  </div>

  <!-- ======================== T1 ======================== -->
  <div class="page-break"></div>
  <h2>T1 — Requirements Baseline &amp; Agile Delivery Plan</h2>

  <h3>Target Audience Personas</h3>
  <table>
    <thead><tr><th style="width:155px;">Persona</th><th style="width:190px;">Context &amp; Technical Goal</th><th>Key Portfolio Need &amp; Success Measure</th></tr></thead>
    <tbody>
      <tr><td><strong>KBTU Instructor / Grader</strong></td><td>Evaluates TSIS #01 architectural rigor, UML alignment, semantic markup, trilingual parity, and privacy ethics.</td><td>Clean 5-page navigation, readable coursework &amp; timeline on <code>education.html</code>, verified test suite and zero fake metrics.</td></tr>
      <tr><td><strong>Tech Recruiter / Internship Lead</strong></td><td>Screens 3rd-year IS students for frontend/backend/game dev internships in 60–90 seconds.</td><td>Immediate scannability via left profile rail, filterable projects on <code>projects.html</code>, live GitHub repo links, spam-safe email reveal.</td></tr>
      <tr><td><strong>Peer Student / Kazakh Visitor</strong></td><td>Reads portfolio on mobile phone (<code>360px</code>) in Kazakh, Russian, or English.</td><td>Natural Kazakh Cyrillic (<em>Ашыбұлақ, ауыл, ҰБТ</em>), zero horizontal scroll, playable MP3/MP4 media on <code>beyond.html</code>.</td></tr>
    </tbody>
  </table>

  <div class="grid-2">
    <div class="card">
      <h3>Project Goals, Scope &amp; Constraints</h3>
      <ul>
        <li><strong>Goals:</strong> Replace generic portfolio templates with a calm, personal student workbench anchored in verified facts (Ashybulak auyl &rarr; 120 ENT &rarr; KBTU 2024–2028) in KK, RU, and EN.</li>
        <li><strong>Scope:</strong> 5 static HTML5 pages, 4 CSS3 modules, 3 vanilla JS modules, 7 local JPGs, 2 MP3s, 1 MP4, SVG sprite, UML specs, and 19 automated QA checks.</li>
        <li><strong>Constraints:</strong> Zero frameworks, zero npm build step, zero <code>fetch()</code> calls, InfinityFree <code>https://</code> <code>htdocs/</code> compatible, full offline <code>file://</code> support.</li>
      </ul>
    </div>
    <div class="card card--garnet">
      <h3>Exclusions &amp; Privacy Boundaries</h3>
      <ul>
        <li><strong>Zero PII / Protected Records:</strong> Strictly zero phone numbers, street/house addresses, 12-digit IINs, or university GPA anywhere. Student ID <code>24B031046</code> stays off the public website.</li>
        <li><strong>Zero Unverified Claims:</strong> No invented awards, testimonials, or metrics; explicitly zero robotics/WRO/LEGO/SPIKE mentions (<code>test_07</code>).</li>
        <li><strong>No Server Backend:</strong> No PHP mail server, SQL database, or tracking/analytics cookies on live <code>tmrln.freedev.app</code>.</li>
      </ul>
    </div>
  </div>

  <h3>Project Risk Register (R-01 – R-05)</h3>
  <table>
    <thead><tr><th style="width:48px;">ID</th><th style="width:155px;">Risk</th><th style="width:62px;">Likelihood</th><th style="width:55px;">Impact</th><th>Concrete Mitigation &amp; Automated Verification</th></tr></thead>
    <tbody>
      <tr><td><code>R-01</code></td><td>SVG <code>&lt;use&gt;</code> blocked by CORS over <code>file://</code></td><td>High</td><td>High</td><td>Canonical <code>assets/doodles.svg</code> symbols mirrored inline inside HTML files so icons render identically offline &amp; HTTPS.</td></tr>
      <tr><td><code>R-02</code></td><td>Raw email harvested by static HTML bots</td><td>High</td><td>Medium</td><td>No raw address or <code>mailto:</code> in <code>contact.html</code>; reconstructed on click via <code>fromCharCode</code> in <code>js/contact.js</code> + <code>#hp-website</code>.</td></tr>
      <tr><td><code>R-03</code></td><td>Missing or drifted KK/RU/EN translations</td><td>Medium</td><td>High</td><td>Central dictionary <code>window.WORKBENCH_I18N</code> verified across all 249 keys per locale by <code>test_04_i18n_key_parity</code>.</td></tr>
      <tr><td><code>R-04</code></td><td>Kazakh Cyrillic missing glyphs or 360px overflow</td><td>Medium</td><td>Medium</td><td>Loaded Bitter, Golos Text, JetBrains Mono (Kazakh Cyrillic verified); checked 0px overflow in Playwright at <code>360×780</code>.</td></tr>
      <tr><td><code>R-05</code></td><td>Accidental PII leak or stale factual drift</td><td>Low</td><td>Critical</td><td>Automated regex tests (<code>test_06</code>, <code>test_07</code>, <code>test_08</code>) block phones, addresses, IINs, GPA, clichés, and robotics strings.</td></tr>
    </tbody>
  </table>

  <h3>Functional Requirements Specification (FR-01 – FR-10)</h3>
  <table>
    <thead><tr><th style="width:54px;">ID</th><th style="width:155px;">Requirement Title</th><th>Detailed Behavioral Specification</th></tr></thead>
    <tbody>
      <tr><td><code>FR-01</code></td><td>Multi-Page Semantic Navigation</td><td>Consistent 5-page header navigation (<code>index</code>, <code>education</code>, <code>projects</code>, <code>beyond</code>, <code>contact</code>), active <code>aria-current="page"</code> indicator, and responsive mobile drawer toggle (<code>aria-expanded</code> / <code>aria-controls</code>).</td></tr>
      <tr><td><code>FR-02</code></td><td>Live Trilingual Engine</td><td>Instant switching between Kazakh (<code>ҚАЗ</code>), Russian (<code>РУС</code>), and English (<code>ENG</code>) updating visible text, <code>&lt;title&gt;</code>, meta description, <code>aria-label</code>, <code>alt</code>, and nav <code>?lang=</code> hrefs with guarded <code>localStorage</code> persistence.</td></tr>
      <tr><td><code>FR-03</code></td><td>Sticky Circular Profile Rail</td><td>Left-column <code>&lt;aside class="profile-rail"&gt;</code> shared across all 5 pages displaying circular <code>88×88</code> <code>avatar.jpg</code> (<code>center 22%</code> crop), KBTU role, Engineering, Teaching/Work, Current Focus, Languages, and direct links.</td></tr>
      <tr><td><code>FR-04</code></td><td>Chronological Timeline &amp; Links</td><td>Karpathy-style vertical timeline from Ashybulak (Pioneer) &rarr; School #125 Taraz (120 ENT + official link) &rarr; KBTU SITE (2024–2028 + official link) &rarr; Summer Assistant &rarr; Younger Classes &rarr; AI Hackathons.</td></tr>
      <tr><td><code>FR-05</code></td><td>KBTU Coursework Grid</td><td>Structured 2-column grid presenting 6 verified KBTU courses (Java OOP, Angular, Django &amp; DRF, CCNA Networks, Algorithms &amp; DS, SQL &amp; PostgreSQL) with technology chips.</td></tr>
      <tr><td><code>FR-06</code></td><td>Filterable Project Index</td><td>Interactive topic filter bar (<code>All</code>, <code>Game Dev</code>, <code>Backend &amp; DB</code>, <code>Hardware</code>, <code>Algorithms &amp; AI</code>) updating 5 cards and live count, plus expandable architecture notes and 3 live GitHub repo buttons (<code>unity_project-</code>, <code>web_dev_project</code>, <code>hackatonon-</code>).</td></tr>
      <tr><td><code>FR-07</code></td><td>Anime Gallery &amp; 30-Yr Dream Video</td><td>Animated <code>1,840+</code> episode counter, 4 lazy-loaded cover posters (<em>One Piece</em>, <em>Naruto</em>, <em>Bakugan</em>, <em>Interstellar</em>), trilingual "Japanese Culture &amp; A 30-Year Dream" narrative, and responsive <code>dream-demo.mp4</code> <code>&lt;video&gt;</code> player.</td></tr>
      <tr><td><code>FR-08</code></td><td>Barça Tribute, Gym &amp; MP3 Studio</td><td>FC Barcelona crest (<code>contain</code> white frame) + Messi UCL trophy photo (<code>cover</code>), Gym card, original English/Russian lyric excerpts, and 2 synchronized HTML5 <code>&lt;audio preload="metadata"&gt;</code> players with seek bars &amp; mutual pause exclusivity.</td></tr>
      <tr><td><code>FR-09</code></td><td>Obfuscated Email Reveal &amp; Copy</td><td>Client-side ASCII reconstruction of the student's obfuscated contact email address via <code>String.fromCharCode()</code> inside <code>js/contact.js</code> upon clicking "Reveal Email", plus "Copy" with offline <code>execCommand("copy")</code> fallback.</td></tr>
      <tr><td><code>FR-10</code></td><td>Honeypot Validated Contact Form</td><td>Local validation enforcing Name (&ge;2 chars), valid Email syntax, and Message (&ge;10 chars) with localized KK/RU/EN errors, <code>aria-live="polite"</code> announcement, and silent <code>#hp-website</code> bot rejection.</td></tr>
    </tbody>
  </table>

  <h3>Non-Functional Requirements Specification (NFR-01 – NFR-08)</h3>
  <table>
    <thead><tr><th style="width:54px;">ID</th><th style="width:155px;">Quality Attribute</th><th>Measurable Target &amp; Verification Rule</th></tr></thead>
    <tbody>
      <tr><td><code>NFR-01</code></td><td>Responsive Layout</td><td>Zero horizontal overflow (<code>scrollWidth &le; innerWidth</code>) from <code>360px</code> mobile to <code>1440px</code> desktop across all 5 pages and 3 locales.</td></tr>
      <tr><td><code>NFR-02</code></td><td>Readability &amp; Typography</td><td>Warm paper/ink palette (<code>#F8F6F0</code> / <code>#141413</code> / <code>#004D98</code> / <code>#A50044</code>), Bitter + Golos Text + JetBrains Mono covering all 9 Kazakh Cyrillic glyphs.</td></tr>
      <tr><td><code>NFR-03</code></td><td>Accessibility &amp; Contrast</td><td>Skip link, semantic landmarks, <code>:focus-visible</code> rings, <code>&lt;noscript&gt;</code> reveal fallback, ARIA states, localized <code>alt</code>/<code>aria-label</code>, <code>prefers-reduced-motion</code> support, and 13/13 palette token pairs &ge; 6.73:1 contrast (no full manual screen-reader audit performed).</td></tr>
      <tr><td><code>NFR-04</code></td><td>Privacy &amp; Data Ethics</td><td>Strictly zero phone, address, IIN, GPA, or raw email in HTML; automated rejection in <code>test_06</code>. Student ID <code>24B031046</code> excluded from live web files.</td></tr>
      <tr><td><code>NFR-05</code></td><td>Client-Side Security</td><td>Zero <code>innerHTML</code> injection of user strings (<code>textContent</code> only), <code>rel="noopener noreferrer"</code> on external links, zero <code>http://</code> mixed content.</td></tr>
      <tr><td><code>NFR-06</code></td><td>Performance &amp; Motion</td><td><code>loading="lazy"</code> off-screen JPGs, <code>preload="metadata"</code> audio/video, CSS transitions restricted strictly to <code>transform</code> and <code>opacity</code> (<code>test_11</code>).</td></tr>
      <tr><td><code>NFR-07</code></td><td>Offline &amp; Host Portability</td><td>Relative URLs only and zero <code>fetch()</code> calls so the identical bundle runs both over <code>https://tmrln.freedev.app</code> and directly via <code>file://</code>.</td></tr>
      <tr><td><code>NFR-08</code></td><td>Maintainability</td><td>Zero frameworks/bundlers, modular separation across 4 CSS and 3 JS files, single source of truth in <code>WORKBENCH_I18N</code>, 19-test regression suite.</td></tr>
    </tbody>
  </table>

  <h3>User Stories &amp; Acceptance Criteria (US-01 / AC-01 – US-06 / AC-06)</h3>
  <table>
    <thead><tr><th style="width:58px;">ID</th><th style="width:170px;">User Story</th><th>Given / When / Then Acceptance Criterion</th></tr></thead>
    <tbody>
      <tr><td><code>US-01</code><br><code>AC-01</code></td><td>As a visitor, I want to switch languages and preserve my preference across page transitions.</td><td><strong>Given</strong> any page over HTTPS or <code>file://</code>, <strong>When</strong> I click <code>ҚАЗ</code>, <code>РУС</code>, or <code>ENG</code>, <strong>Then</strong> all text, titles, descriptions, alt tags, and nav <code>?lang=</code> links update immediately with 249-key parity.</td></tr>
      <tr><td><code>US-02</code><br><code>AC-02</code></td><td>As a reviewer, I want to trace Temirlan's verified schooling and coursework with official institutional links.</td><td><strong>Given</strong> <code>education.html</code>, <strong>When</strong> I read the timeline and grid, <strong>Then</strong> Ashybulak &rarr; School #125 (120 ENT + official link) &rarr; KBTU SITE (2024–2028 + official link) and 6 courses render without PII or GPA.</td></tr>
      <tr><td><code>US-03</code><br><code>AC-03</code></td><td>As a technical recruiter, I want to filter projects, toggle architecture notes, and open code repositories.</td><td><strong>Given</strong> <code>projects.html</code>, <strong>When</strong> I filter by category and expand a card, <strong>Then</strong> visible cards &amp; counter update, <code>aria-expanded</code> toggles architecture notes, and all 3 GitHub repo links work.</td></tr>
      <tr><td><code>US-04</code><br><code>AC-04</code></td><td>As a reader on <code>beyond.html</code>, I want to explore posters, watch the dream video, view Barça tribute photos, and play MP3s.</td><td><strong>Given</strong> <code>beyond.html</code>, <strong>When</strong> I scroll and interact, <strong>Then</strong> 4 posters, <code>dream-demo.mp4</code>, uncropped <code>barca-crest.jpg</code>, and <code>messi-ucl.jpg</code> render cleanly, and playing one MP3 pauses the other.</td></tr>
      <tr><td><code>US-05</code><br><code>AC-05</code></td><td>As a contact, I want to reveal/copy the email safely or validate a message without exposing raw email to scrapers.</td><td><strong>Given</strong> <code>contact.html</code>, <strong>When</strong> I reveal/copy email or test invalid/bot submissions, <strong>Then</strong> the email builds only on click, copy works offline, errors localize, and <code>#hp-website</code> blocks bots.</td></tr>
      <tr><td><code>US-06</code><br><code>AC-06</code></td><td>As a mobile or keyboard user, I want accessible landmark navigation and clean 360px layout without horizontal scroll.</td><td><strong>Given</strong> all 5 pages at <code>360×780</code> or via keyboard Tab/Enter, <strong>When</strong> navigating all sections, <strong>Then</strong> <code>scrollWidth &le; innerWidth</code>, 0 console errors occur, ARIA/focus states stay visible, and palette contrast passes &ge; 4.5:1 checks.</td></tr>
    </tbody>
  </table>

  <h3>MoSCoW Backlog, 3 Sprint Iterations &amp; 5 Teacher Supervision Checkpoints</h3>
  <div class="grid-2">
    <div class="card">
      <h3>3 Agile Sprint Iterations (MoSCoW Executed)</h3>
      <ul>
        <li><strong>Sprint 1 — Foundation &amp; Layout (<code>v1</code>):</strong> Built 5-page semantic structure, Mihail Eric sticky rail, Lex Fridman projects, Karpathy timeline, Blaugrana palette, <code>i18n.js</code> engine, contact reveal/honeypot, and UML diagrams. <em>(Must Have)</em></li>
        <li><strong>Sprint 2 — Authentic Content &amp; Media:</strong> Replaced placeholders with real MP3 tracks (<code>tell-me.mp3</code>, <code>lokony-volos.mp3</code>) &amp; corrected lyrics, 4 anime/film posters + 30-Year Dream narrative + AI video <code>dream-demo.mp4</code>, circular portrait <code>avatar.jpg</code> across all 5 pages, Barça crest &amp; Messi UCL cards, and GitHub/KBTU/125 links. Prototyped a 4-Asyk <em>Иіру</em> mini-game. <em>(Should Have)</em></li>
        <li><strong>Sprint 3 — Scope Pruning, QA &amp; Launch:</strong> Intentionally removed the interactive Asyk mini-game (<code>js/asyk.js</code>) to preserve calm editorial focus; purged residual robotics wording across EN/RU/KK; hardened 19/19 tests; pushed live bundle to <code>https://tmrln.freedev.app</code>; completed full verification audit (<code>{AUDITED_SHORT_SHA}</code>).</li>
      </ul>
    </div>
    <div class="card card--garnet">
      <h3>5 Supervision Checkpoints (#01 – #05)</h3>
      <ol>
        <li><strong>Checkpoint #01 — Baseline &amp; Spec:</strong> Approved 3-reference editorial design, privacy boundary (zero phone/address/IIN/GPA), and requirements matrix. <em>Delta:</em> Fixed "Zhambyl Auyl" &rarr; Ashybulak (Pioneer) auyl, Zhambyl Region.</li>
        <li><strong>Checkpoint #02 — Static Architecture (<code>v1</code>):</strong> Verified 5-page responsive skeleton, <code>?lang=</code> switcher, obfuscated contact &amp; UML models. <em>Delta:</em> Added inline SVG symbol mirroring for <code>file://</code> CORS.</li>
        <li><strong>Checkpoint #03 — Authentic Media Drop:</strong> Integrated circular portrait, 4 posters, MP3 players, lyrics, AI video, and Barça/Messi gallery. <em>Delta:</em> Adjusted Messi <code>2:3</code> frame (<code>center 68%</code>) so trophy &amp; #10 stayed uncropped.</li>
        <li><strong>Checkpoint #04 — Factuality &amp; Scope Cleanup:</strong> Removed Asyk mini-game cleanly and eliminated leftover robotics wording in <code>js/i18n.js</code> &amp; HTML fallbacks. <em>Delta:</em> Reached 19/19 checks with strict <code>test_07</code>.</li>
        <li><strong>Checkpoint #05 — Audit, Verification &amp; Submission:</strong> Removed stale CSS comments (<code>{AUDITED_SHORT_SHA}</code>), ran 30 HTTP + 15 <code>file://</code> browser sweeps + 13-pair contrast audit, and packaged submission assets.</li>
      </ol>
    </div>
  </div>

  <!-- ======================== T2 ======================== -->
  <h2>T2 — Content Inventory, Privacy Classification &amp; Ethical Review</h2>

  <h3>3-Language Content Inventory (249 Keys × 3 Locales = 747 Localized Strings)</h3>
  <table>
    <thead><tr><th style="width:240px;">Content Domain (<code>js/i18n.js</code>)</th><th style="width:120px;">Keys per Locale</th><th>Localization Parity &amp; Linguistic Scope</th></tr></thead>
    <tbody>
      {domain_table_rows}
      <tr><td><strong>Total Audited Inventory</strong></td><td><strong><code>249</code> keys / locale</strong></td><td><strong><code>747</code> localized strings</strong> · Verified 100% parity by <code>test_04_i18n_key_parity</code> &amp; all 9 Kazakh Cyrillic glyphs by <code>test_05</code>.</td></tr>
    </tbody>
  </table>

  <h3>Public / Private / Omitted Data Classification &amp; Ethical Security Design</h3>
  <table>
    <thead><tr><th style="width:130px;">Data Tier</th><th style="width:140px;">Status</th><th>Fields &amp; Ethical / Security Rationale</th></tr></thead>
    <tbody>
      <tr><td><strong>Public Verified Profile</strong></td><td>Published on <code>tmrln.freedev.app</code></td><td>Name (Islam Temirlan / Ислам Темірлан), Ashybulak (Pioneer) auyl, School #125 Taraz (120 ENT), KBTU SITE IS (2024–2028), 6 courses, Summer Assistant with brother, teaching younger classes, GitHub, LinkedIn, projects, hobbies, lyrics, portrait.</td></tr>
      <tr><td><strong>Submission-Only Academic ID</strong></td><td>Excluded from Web · Kept in <code>submission/</code> Only</td><td>Student ID <code>24B031046</code> is included strictly inside offline TSIS #01 submission deliverables (<code>01_Report.pdf</code>, <code>03_AI_Evidence.pdf</code>, <code>04_Demo.txt</code>) and never published in live web HTML/CSS/JS or screenshots.</td></tr>
      <tr><td><strong>Omitted Private PII</strong></td><td><strong>Strictly Omitted (0 Instances)</strong></td><td>Zero phone numbers, zero home/street/apartment addresses, zero 12-digit national IINs, zero university GPA figures — enforced automatically by <code>test_06_zero_forbidden_private_info</code>.</td></tr>
      <tr><td><strong>Scraper &amp; Bot Protection</strong></td><td>Active Client-Side Guard</td><td>No raw email or <code>mailto:</code> exists in HTML source; <code>js/contact.js</code> reconstructs the address dynamically via ASCII char codes only on click. Hidden off-screen <code>#hp-website</code> input traps and rejects automated spam bots.</td></tr>
    </tbody>
  </table>

  <h3>Copyright, Originality &amp; Source Attribution Matrix</h3>
  <table>
    <thead><tr><th style="width:165px;">Media Asset</th><th style="width:125px;">Category</th><th>Rights Holder &amp; Fair Non-Commercial Educational Rationale</th></tr></thead>
    <tbody>
      <tr><td><code>assets/img/avatar.jpg</code></td><td>Student Original</td><td>Personal portrait taken at KBTU; owned by Islam Temirlan.</td></tr>
      <tr><td><code>assets/img/one-piece.jpg</code>, <code>naruto.jpg</code>, <code>bakugan.jpg</code>, <code>interstellar.jpg</code></td><td>3rd-Party Promotional / Fan Art</td><td>Respective copyright holders (Toei Animation / Shueisha / Spin Master / Paramount); showcased strictly for non-commercial TSIS #01 academic portfolio review with full attribution in <code>README.md</code>.</td></tr>
      <tr><td><code>assets/img/barca-crest.jpg</code>, <code>assets/img/messi-ucl.jpg</code></td><td>3rd-Party Club / Editorial Reference</td><td>Respective trademark &amp; photo copyright holders (FC Barcelona / UEFA editorial reference); displayed non-commercially in the personal football interest block with localized <code>alt</code> and <code>README.md</code> attribution.</td></tr>
      <tr><td><code>assets/video/dream-demo.mp4</code></td><td>AI-Generated Concept Video</td><td>Prompted by Islam Temirlan as a conceptual preview of his 30-year virtual-world goal; transparently badged as <code>AI CONCEPT DEMO</code> across all 3 locales.</td></tr>
      <tr><td><code>assets/audio/tell-me.mp3</code>, <code>assets/audio/lokony-volos.mp3</code></td><td>Student Lyrics + AI Music Tool</td><td>Original English and Russian lyrics authored by Islam Temirlan and rendered via AI studio tools; explicitly credited as AI-assisted studio tracks on <code>beyond.html</code>.</td></tr>
    </tbody>
  </table>

  <!-- ======================== T3 ======================== -->
  <h2>T3 — Software Design, Sitemap, Wireframes &amp; UML Models</h2>
  {SITEMAP_SVG}
  {WIREFRAMES_SVG}

  <figure class="figure-box">
    <img src="{uc_img}" alt="Use Case UML Diagram">
    <figcaption>Figure 3 — Rendered Use Case UML Diagram from docs/diagrams/use_case.mmd (8 use cases, 4 actors, anti-bot boundary)</figcaption>
  </figure>
  <figure class="figure-box">
    <img src="{comp_img}" alt="Component Architecture UML Diagram">
    <figcaption>Figure 4 — Rendered Component Architecture UML Diagram from docs/diagrams/component.mmd (5 HTML pages, 4 CSS, 3 JS, local assets, 19 tests)</figcaption>
  </figure>

  <h3>Plain-JS Localization Mechanism, Design Decisions &amp; Licenses</h3>
  <p>Because the portfolio must operate identically over both HTTPS (<code>https://tmrln.freedev.app</code>) and direct offline disk opening (<code>file://</code>), loading JSON translations via <code>fetch()</code> was rejected upfront (blocked by browser CORS on <code>file://</code>). Instead, <code>js/i18n.js</code> exposes a global <code>window.WORKBENCH_I18N</code> dictionary loaded synchronously via standard <code>&lt;script src="js/i18n.js"&gt;</code>. On <code>DOMContentLoaded</code>, <code>js/main.js</code> resolves locale priority (<code>?lang=</code> query param &rarr; <code>try/catch</code> <code>localStorage</code> &rarr; <code>&lt;html lang&gt;</code> &rarr; <code>"en"</code>), updates all <code>[data-i18n*]</code> nodes safely with <code>textContent</code>, updates <code>&lt;title&gt;</code> and <code>meta[name="description"]</code>, and rewrites internal <code>[data-nav-link]</code> anchors with <code>?lang=&lt;active&gt;</code>.</p>
  <table>
    <thead><tr><th style="width:155px;">Design Decision</th><th style="width:190px;">Selected Option</th><th>Alternative Considered, Trade-Off &amp; Rationale</th></tr></thead>
    <tbody>
      <tr><td><strong>Zero-Framework Stack</strong></td><td>Semantic HTML5 + Modular CSS3 + Vanilla JS</td><td>Rejected Angular/React SPA + bundler to eliminate build failures, shrink deployment payload, and make InfinityFree <code>htdocs/</code> drag-and-drop effortless. Trade-off: shared navbar/rail markup lives in 5 HTML files, verified by <code>tests/test_site.py</code>.</td></tr>
      <tr><td><strong>Inline SVG Symbol Mirrors</strong></td><td>Mirror <code>assets/doodles.svg</code> symbols inline inside HTML</td><td>Rejected external-only <code>&lt;use href="assets/doodles.svg#..."&gt;</code> because Chrome blocks external SVG fragment loads on <code>file://</code> due to CORS. Trade-off: adds ~1.5 KB inline markup per page in exchange for 100% offline fidelity.</td></tr>
      <tr><td><strong>Client-Side Contact Guard</strong></td><td><code>fromCharCode</code> email reveal + honeypot local check</td><td>Rejected InfinityFree PHP mail scripts that expose credentials or break offline parity. Trade-off: visitors send mail via their own client/copy instead of automatic server dispatch.</td></tr>
    </tbody>
  </table>
  <p style="font-size:8.4pt; color:#524E47;"><strong>Third-Party Licenses:</strong> Portfolio source code &copy; 2026 Islam Temirlan under the <strong>MIT License</strong> (<code>LICENSE</code>). Google Fonts typography (<strong>Bitter</strong>, <strong>Golos Text</strong>, <strong>JetBrains Mono</strong>) used over HTTPS under the <strong>SIL Open Font License 1.1</strong>.</p>

  <!-- ======================== T4 & T5 ======================== -->
  <h2>T4 &amp; T5 — Implementation Architecture &amp; Multilingual Experience</h2>
  <div class="grid-2">
    <div class="card">
      <h3>Clean Repository Architecture (<code>https://github.com/temirlan-islam/TSIS</code> · <code>{AUDITED_SHORT_SHA}</code>)</h3>
<pre style="margin-bottom:0;">.
├── index.html · education.html · projects.html
├── beyond.html · contact.html
├── css/
│   ├── tokens.css (Paper #F8F6F0, Blaugrana #004D98/#A50044)
│   ├── base.css · components.css · pages.css
├── js/
│   ├── i18n.js (249 keys × KK/RU/EN)
│   ├── main.js (i18n, drawer, reveal, filters, counter, audio)
│   └── contact.js (fromCharCode reveal, copy fallback, honeypot)
├── assets/ (doodles.svg, img/*.jpg, audio/*.mp3, video/dream-demo.mp4)
├── docs/diagrams/ (use_case.mmd/.puml, component.mmd/.puml)
├── tests/test_site.py (19 automated unittest checks)
├── README.md · AGENTS.md · LICENSE · .gitignore
└── submission/ (01_Report.pdf, 03_AI_Evidence.pdf, 04_Demo.txt, evidence/, src/)</pre>
    </div>
    <div class="card card--garnet">
      <h3>Engineering Conventions &amp; Trilingual Integrity</h3>
      <ul>
        <li><strong><code>AGENTS.md</code> &amp; <code>README.md</code>:</strong> Codify zero-framework, transform/opacity motion rules, relative-path rules, privacy bans, and InfinityFree deployment steps.</li>
        <li><strong>Kazakh Cyrillic Completeness:</strong> Fonts and dictionaries verified for all 9 Kazakh characters (<code>ә, ғ, қ, ң, ө, ұ, ү, һ, і</code>) plus idiomatic terms (<em>Ашыбұлақ, асық, ауыл, ҰБТ</em>).</li>
        <li><strong>Zero-Truncation Layout:</strong> Longer Russian titles (<em>«Учебные сборки на Django REST и PostgreSQL»</em>) and Kazakh labels wrap cleanly inside <code>360px</code> mobile cards with zero horizontal scrolling.</li>
      </ul>
    </div>
  </div>

  <!-- ======================== T6 ======================== -->
  <h2>T6 — Testing, Contrast Audit, Browser Matrix &amp; Peer Verification</h2>
  <h3>Requirements Traceability Matrix (AC-01 – AC-06)</h3>
  <table>
    <thead><tr><th style="width:52px;">AC</th><th style="width:195px;">Automated Tests (<code>tests/test_site.py</code>)</th><th>Observed Browser &amp; Audit Evidence</th><th style="width:58px;">Result</th></tr></thead>
    <tbody>
      <tr><td><code>AC-01</code></td><td><code>test_03</code>, <code>test_04_i18n_key_parity</code>, <code>test_05</code></td><td>Switched <code>kk</code>/<code>ru</code>/<code>en</code> via click &amp; URL across all 15 HTTP pairs + all 15 <code>file://</code> pairs; 249/249/249 parity verified.</td><td><span class="tag">PASS</span></td></tr>
      <tr><td><code>AC-02</code></td><td><code>test_06</code>, <code>test_07</code>, <code>test_09</code>, <code>test_13</code></td><td>Verified Ashybulak, 120 ENT, School #125 link, KBTU link, 6 courses, and zero PII/robotics strings.</td><td><span class="tag">PASS</span></td></tr>
      <tr><td><code>AC-03</code></td><td><code>test_10</code>, <code>test_13_signature_interactions</code></td><td>Clicked all 5 filters (<code>5, 1, 1, 1, 2</code> cards), toggled <code>aria-expanded</code> notes, verified 3 GitHub repo links.</td><td><span class="tag">PASS</span></td></tr>
      <tr><td><code>AC-04</code></td><td><code>test_14</code>, <code>test_15</code>, <code>test_16</code>, <code>test_18</code>, <code>test_19</code></td><td>Verified 1,840+ counter, 4 posters, <code>dream-demo.mp4</code> ({bm['video']['width']}×{bm['video']['height']}, {bm['video']['duration']}s), Barça/Messi, 2 MP3s ({bm['audios'][0]['duration']}s / {bm['audios'][1]['duration']}s) + mutual pause.</td><td><span class="tag">PASS</span></td></tr>
      <tr><td><code>AC-05</code></td><td><code>test_06</code>, <code>test_12_contact_honeypot_and_privacy</code></td><td>Verified no raw email on load, invalid field errors, <code>#hp-website</code> bot block, local submit status, click reveal &amp; copy.</td><td><span class="tag">PASS</span></td></tr>
      <tr><td><code>AC-06</code></td><td><code>test_01</code>, <code>test_02</code>, <code>test_10</code>, <code>test_11</code>, <code>test_17</code></td><td>30 HTTP + 15 <code>file://</code> checks: 0 errors, 0 overflows, mobile drawer Escape close, 13/13 palette pairs &ge; 6.73:1 contrast.</td><td><span class="tag">PASS</span></td></tr>
    </tbody>
  </table>

  <h3>Verbatim Output of Automated Verification Suite (<code>python tests/test_site.py</code>)</h3>
  <pre>{test_txt}</pre>

  <h3>Programmatic Palette Contrast &amp; Semantic Accessibility Audit</h3>
  <p style="font-size:8.3pt; color:#524E47;">Computed luminance contrast ratios directly from <code>css/tokens.css</code> alongside automated DOM landmark, skip-link, ARIA, and keyboard checks in Playwright. All 13 measured color pairs exceed the 4.5:1 normal-text threshold (lowest: 6.73:1; 12 of 13 exceed 7.0:1). <em>Scope boundary: no full manual screen-reader (NVDA/VoiceOver) WCAG 2.1 AA audit was performed.</em></p>
  <table class="qa-matrix">
    <thead><tr><th style="width:140px;">UI Element</th><th>Token Pair (Foreground / Background)</th><th style="width:65px;">Ratio</th><th style="width:70px;">Threshold</th><th>Where Applied</th></tr></thead>
    <tbody>
      {contrast_rows}
    </tbody>
  </table>

  <h3>Interactive Browser &amp; Live Host Verification Results (Playwright Chromium)</h3>
  <table class="qa-matrix">
    <thead><tr><th style="width:165px;">Verified Feature</th><th style="width:190px;">Action Performed</th><th>Observed Result</th><th style="width:55px;">Status</th></tr></thead>
    <tbody>
      <tr><td><strong>Live Language Persist</strong></td><td>Clicked <code>ҚАЗ</code>/<code>РУС</code>/<code>ENG</code> &amp; clicked nav link</td><td>Title &amp; <code>&lt;html lang&gt;</code> updated live; HTTP nav &rarr; <code>{ix['langSwitch']['crossPageHttpLangAfterClick']}</code>, <code>file://</code> nav &rarr; <code>{ix['langSwitch']['crossPageFileLangAfterClick']}</code> (<code>?lang=kk</code>)</td><td><span class="tag">PASS</span></td></tr>
      <tr><td><strong>Mobile Drawer (360px)</strong></td><td>Clicked <code>#menu-toggle</code> then pressed <code>Escape</code></td><td><code>aria-expanded</code> toggled <code>false &rarr; {ix['mobileDrawer']['afterClick']['expanded']} &rarr; {ix['mobileDrawer']['afterEscape']['expanded']}</code>; <code>.open</code> removed cleanly</td><td><span class="tag">PASS</span></td></tr>
      <tr><td><strong>Project Filters &amp; Notes</strong></td><td>Clicked all 5 filters + <code>.project-details-btn</code></td><td>Visible counts: <code>all={proj_f['all']['visibleCards']}, game={proj_f['game']['visibleCards']}, backend={proj_f['backend']['visibleCards']}, hardware={proj_f['hardware']['visibleCards']}, algo={proj_f['algo']['visibleCards']}</code>; <code>aria-expanded="{ix['projects']['detailsAfter']}"</code></td><td><span class="tag">PASS</span></td></tr>
      <tr><td><strong>Beyond Media &amp; Audio</strong></td><td>Loaded posters, MP4, Barça/Messi, played both MP3s</td><td>All 6 JPGs loaded (<code>naturalWidth &ge; 560</code>); Track 1 play paused Track 0 (<code>paused={bm['track0PausedAfterTrack1Play']}</code>)</td><td><span class="tag">PASS</span></td></tr>
      <tr><td><strong>Contact Defense Flow</strong></td><td>Tested invalid, honeypot, valid, reveal &amp; copy</td><td>Raw email hidden initially; 3 errors triggered; honeypot blocked; reveal OK; button showed <code>{cnt['copyButtonTextAfterClick']}</code></td><td><span class="tag">PASS</span></td></tr>
      <tr><td><strong>Live HTTPS Probe</strong></td><td>Visited <code>https://tmrln.freedev.app/</code> in Chrome</td><td>HTTP <code>{lp.get('status')}</code> &rarr; loaded real DOM (<code>main={lp.get('hasMain')}</code>, <code>rail={lp.get('hasRail')}</code>, {lp.get('bodyLen')} chars)</td><td><span class="tag">PASS</span></td></tr>
    </tbody>
  </table>

  <h3>Complete Playwright Browser QA Matrix (30 HTTP Combos + All 15 Direct <code>file://</code> Combos)</h3>
  <table class="qa-matrix">
    <thead><tr><th>Environment &amp; Viewport</th><th>Page</th><th>Locale</th><th>Measured Width vs Viewport</th><th>Errors</th><th>DOM / SVG Symbols</th><th>Status</th></tr></thead>
    <tbody>
      {''.join(http_rows)}
      {''.join(file_rows)}
    </tbody>
  </table>

  <div class="grid-2">
    <div class="card">
      <h3>Automated Security &amp; Safe-DOM Checks</h3>
      <ul style="font-size:8pt; margin-bottom:0;">
        <li><span class="tag">PASS</span> <strong>No XSS Sinks:</strong> i18n and form status updates assign <code>textContent</code> only; zero untrusted <code>innerHTML</code>.</li>
        <li><span class="tag">PASS</span> <strong>Anti-Scraper Contact:</strong> Zero raw email/<code>mailto:</code> in HTML; reconstructed on click in <code>js/contact.js</code>.</li>
        <li><span class="tag">PASS</span> <strong>Honeypot Trap:</strong> Hidden <code>#hp-website</code> rejected automated submission in Playwright.</li>
        <li><span class="tag">PASS</span> <strong>Transport Safety:</strong> Zero <code>http://</code> mixed content (<code>test_03</code>); external links enforce <code>rel="noopener noreferrer"</code>.</li>
      </ul>
    </div>
    <div class="card card--garnet">
      <h3>User-Reported Manual Peer Review (Outside Automated Suite)</h3>
      <p style="font-size:8pt;"><strong>Reviewer Reported by Student:</strong> <code>Uali Nurlybek</code></p>
      <p style="font-size:7.9pt; color:#524E47; margin-bottom:4px;"><em>Note: Recorded directly from the student's peer feedback session (distinct from automated <code>test_site.py</code> and Playwright checks above):</em></p>
      <p style="font-size:8pt; margin-bottom:0;">Reviewed <code>https://tmrln.freedev.app</code> in <code>ҚАЗ</code>, <code>РУС</code>, and <code>ENG</code> on mobile (~<code>360px</code>) and desktop, checked wrapping across all 5 pages, verified audio/video playback, project filters, and contact reveal interaction without observing visual breaks.</p>
    </div>
  </div>

  <!-- ======================== T7 ======================== -->
  <h2>T7 — Selected AI Workflow Excerpts &amp; Agentic Review Evidence</h2>
  <p>AI assistance via <strong>Google Antigravity IDE + Gemini</strong> operated under explicit repository guardrails in <code>AGENTS.md</code> and regression verification in <code>tests/test_site.py</code>. <strong>Selected prompt/response excerpts and summaries</strong> are preserved in <code>submission/03_AI_Evidence.pdf</code> (not raw unedited transcripts).</p>
  <table>
    <thead><tr><th style="width:72px;">Phase</th><th style="width:165px;">Workflow Stage</th><th>Concrete Output Used, Issue Caught &amp; Verification Source</th></tr></thead>
    <tbody>
      <tr><td><strong>Phase 1</strong></td><td>Planning &amp; 3-Reference Design</td><td>Synthesized Mihail Eric rail, Lex Fridman projects, Karpathy timeline. Fixed early Zhambyl/Ashybulak conflation.</td></tr>
      <tr><td><strong>Phase 2</strong></td><td>Core 5-Page Build (<code>v1</code>)</td><td>Built 5 HTML5 pages, CSS token layers, <code>i18n.js</code>, and <code>contact.js</code> obfuscation. Verified via <code>test_01..test_12</code>.</td></tr>
      <tr><td><strong>Phase 3</strong></td><td>Content Refactor &amp; Pruning</td><td>Wired real MP3 tracks &amp; corrected lyrics, GitHub/KBTU/125 links; built Sprint 2 Asyk prototype then cleanly pruned it in Sprint 3.</td></tr>
      <tr><td><strong>Phase 4</strong></td><td>Visual Media Integration</td><td>Integrated <code>avatar.jpg</code> across 5 pages, 4 anime/film posters, <code>dream-demo.mp4</code>, and Barça crest + Messi UCL (framing refined).</td></tr>
      <tr><td><strong>Phase 5</strong></td><td>Automated &amp; Browser QA</td><td>Expanded <code>tests/test_site.py</code> to 19 checks; fixed <code>/favicon.ico</code> 404 and offline clipboard errors across Playwright sweeps.</td></tr>
      <tr><td><strong>Phase 6</strong></td><td>Audit &amp; Factuality Hardening</td><td>Purged residual robotics wording across EN/RU/KK, cleaned stale CSS comment (<code>{AUDITED_SHORT_SHA}</code>), added 15 <code>file://</code> + contrast audits.</td></tr>
    </tbody>
  </table>

  <h3>Agentic Code Review Decisions (3 Accepted · 1 Corrected · 1 Rejected)</h3>
  <table>
    <thead><tr><th style="width:92px;">Decision</th><th style="width:175px;">Finding &amp; File Reference</th><th>Technical Rationale &amp; Applied Action</th></tr></thead>
    <tbody>
      <tr><td><span class="tag">ACCEPTED #1</span></td><td>Offline Clipboard Fallback<br><code>js/contact.js</code></td><td>Added temporary textarea + <code>document.execCommand("copy")</code> fallback when <code>navigator.clipboard</code> rejects over <code>file://</code>.</td></tr>
      <tr><td><span class="tag">ACCEPTED #2</span></td><td>No-JS Reveal Fallback<br>All 5 HTML <code>&lt;head&gt;</code> blocks</td><td>Added <code>&lt;noscript&gt;&lt;style&gt;.reveal&#123;opacity:1!important;transform:none!important;&#125;&lt;/style&gt;&lt;/noscript&gt;</code> so cards remain readable without JS.</td></tr>
      <tr><td><span class="tag">ACCEPTED #3</span></td><td>Street Regex &amp; SVG Favicon<br><code>test_site.py</code> + 5 HTML files</td><td>Added street/apartment regex checks in <code>test_06</code> and embedded inline SVG <code>TI</code> data-URI favicons stopping browser 404 console errors.</td></tr>
      <tr><td><span class="tag tag--cor">CORRECTED #1</span></td><td>Geography &amp; Robotics Wording<br><code>js/i18n.js</code> + HTML + Docs</td><td>Corrected origin wording to Ashybulak (Pioneer) and replaced leftover "Robotics" wording with "Summer assistant (with my brother)" across EN/RU/KK.</td></tr>
      <tr><td><span class="tag tag--rej">REJECTED #1</span></td><td>Remove Inline SVG Mirrors<br>5 HTML files vs <code>doodles.svg</code></td><td>Rejected because Chromium CORS blocks external <code>&lt;use href="assets/doodles.svg#..."&gt;</code> over <code>file://</code>. Keeping inline mirrors guarantees offline portability.</td></tr>
    </tbody>
  </table>

  <!-- ======================== T8 ======================== -->
  <h2>T8 — Deployment Evidence, Visual Captures &amp; Engineering Reflection</h2>
  <p><strong>InfinityFree Deployment (<code>https://tmrln.freedev.app</code>):</strong> Uploaded all 5 HTML pages, <code>css/</code>, <code>js/</code>, and <code>assets/</code> directly into <code>/htdocs/</code> over HTTPS while keeping <code>submission/</code>, <code>tests/</code>, and <code>docs/</code> out of live hosting. <em>Note observed in Figure 5: InfinityFree's default placeholder file <code>index2.html</code> still sits inside <code>htdocs/</code> alongside <code>index.html</code> (which serves as the default root index) and is queued for deletion.</em></p>
  <figure class="figure-box">
    <img src="{host_img}" alt="InfinityFree File Manager htdocs screenshot">
    <figcaption>Figure 5 — submission/evidence/deployment_infinityfree_filemanager.png (live htdocs/ bundle: assets/, css/, js/, and 5 HTML files)</figcaption>
  </figure>

  <h3>Desktop HTTP &amp; Offline <code>file://</code> Verification Captures (<code>1280×800</code> · Unedited Browser Screenshots)</h3>
  <div class="shot-grid-desk">
    <figure class="shot-card"><img src="{desk_home}" alt="Desktop index.html"><figcaption>index_en_1280x800_http.png — Rail + Currently + Path</figcaption></figure>
    <figure class="shot-card"><img src="{desk_edu}" alt="Desktop education.html"><figcaption>education_en_1280x800_http.png — Timeline + 125/KBTU Links</figcaption></figure>
    <figure class="shot-card"><img src="{desk_proj}" alt="Desktop projects.html"><figcaption>projects_en_1280x800_http.png — Filter Bar + 5 Cards</figcaption></figure>
    <figure class="shot-card"><img src="{desk_beyond_top}" alt="Desktop beyond.html top"><figcaption>beyond-posters_en_1280x800_http.png — 1,840+ &amp; 4 Posters</figcaption></figure>
    <figure class="shot-card"><img src="{desk_beyond_media}" alt="Desktop beyond.html dream and barca"><figcaption>beyond-media_en_1280x800_http.png — Dream MP4 + Barça/Messi</figcaption></figure>
    <figure class="shot-card"><img src="{desk_beyond_audio}" alt="Desktop beyond.html lyrics and MP3"><figcaption>beyond-audio_en_1280x800_http.png — Lyrics + MP3 Studio</figcaption></figure>
    <figure class="shot-card"><img src="{desk_contact}" alt="Desktop contact.html"><figcaption>contact_en_1280x800_http.png — Obfuscated Email + Honeypot</figcaption></figure>
    <figure class="shot-card"><img src="{file_home_kk}" alt="Offline file:// index.html Kazakh"><figcaption>index_kk_1280x800_file.png — Offline file:// Kazakh Parity</figcaption></figure>
  </div>

  <h3>Mobile Verification Captures (<code>360×780</code> · All 5 Pages · 0px Horizontal Overflow)</h3>
  <div class="shot-grid-mob">
    <figure class="shot-card"><img src="{mob_home}" alt="Mobile index.html"><figcaption>index_kk<wbr>_360x780_http.png</figcaption></figure>
    <figure class="shot-card"><img src="{mob_edu}" alt="Mobile education.html"><figcaption>education_en<wbr>_360x780_http.png</figcaption></figure>
    <figure class="shot-card"><img src="{mob_proj}" alt="Mobile projects.html"><figcaption>projects_ru<wbr>_360x780_http.png</figcaption></figure>
    <figure class="shot-card"><img src="{mob_beyond}" alt="Mobile beyond.html"><figcaption>beyond_en<wbr>_360x780_http.png</figcaption></figure>
    <figure class="shot-card"><img src="{mob_contact}" alt="Mobile contact.html"><figcaption>contact_en<wbr>_360x780_http.png</figcaption></figure>
  </div>

  <div class="reflection-box">
    <h3 style="margin-top:0; color:#A50044;">Engineering Reflection (Evolution, Verification, Limitations &amp; Next Steps)</h3>
    {reflection_html}
    <div class="reflection-meta">Verified Word Count: {word_count} words (Strict TSIS #01 Target: 400–600 words)</div>
  </div>

  <!-- ======================== APPENDIX A ======================== -->
  <div class="page-break"></div>
  <h2>Appendix A — Verbatim UML Source Code Listings (<code>docs/diagrams/</code>)</h2>
  <div class="grid-2">
    <div>
      <h3>A.1 Mermaid Use Case (<code>use_case.mmd</code>)</h3>
      <pre class="appendix-pre">{uc_mmd}</pre>
      <h3>A.4 PlantUML Component (<code>component.puml</code>)</h3>
      <pre class="appendix-pre">{comp_puml}</pre>
    </div>
    <div>
      <h3>A.2 Mermaid Component Architecture (<code>component.mmd</code>)</h3>
      <pre class="appendix-pre">{comp_mmd}</pre>
      <h3>A.3 PlantUML Use Case (<code>use_case.puml</code>)</h3>
      <pre class="appendix-pre">{uc_puml}</pre>
    </div>
  </div>
</body>
</html>
"""


def build_ai_evidence_html() -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>TSIS #01 AI Workflow Excerpts &amp; Review Evidence — Islam Temirlan (24B031046)</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bitter:wght@600;700;800&family=Golos+Text:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
<style>{SHARED_CSS}</style>
</head>
<body>
  <div class="top-stripe"></div>
  <section class="cover-hero" style="padding:13px 16px;">
    <span class="kicker">KBTU · SITE · SOFTWARE ENGINEERING · TSIS #01 · SELECTED EXCERPTS &amp; SUMMARIES</span>
    <h1>AI Workflow Excerpts &amp; Agentic Code Review Evidence</h1>
    <p style="margin-bottom:4px; color:#524E47; font-size:8.9pt;">Selected prompt/response excerpts and verification summaries across six development phases plus the formal Agentic Code Review conducted while engineering Islam Temirlan's 5-page trilingual personal portfolio (note: these are curated summaries rather than raw unedited session logs).</p>
    <div class="meta-grid">
      <div class="meta-item"><strong>Student Name &amp; ID:</strong> Islam Temirlan · <code>24B031046</code> <em>(submission docs only)</em></div>
      <div class="meta-item"><strong>Program &amp; Live URL:</strong> KBTU SITE IS (2024–2028) · <code>https://tmrln.freedev.app</code></div>
      <div class="meta-item"><strong>GitHub &amp; Audited Commit:</strong> <code>github.com/temirlan-islam/TSIS</code> · <code>main</code> (<code>{AUDITED_SHORT_SHA}</code>)</div>
      <div class="meta-item"><strong>Platform, Guardrails &amp; Date:</strong> Google Antigravity IDE + Gemini · <code>AGENTS.md</code> · Dec 06, 2026</div>
    </div>
  </section>

  <h2>1. Selected Excerpts and Summaries of AI Workflow (Phases 1–6)</h2>

  <div class="ex-card">
    <div class="ex-head">Phase 1 · Planning &amp; 3-Reference Editorial Design Synthesis <span>Google Antigravity + Gemini · Session Planning</span></div>
    <table class="ex-table">
      <tr><td class="ex-label">Prompt Excerpt</td><td><em>"Synthesize three design references: (1) Mihail Eric sticky left profile rail, (2) Lex Fridman distraction-free top nav &amp; grouped showcase, (3) Andrej Karpathy vertical chronological timeline... Build a 5-page trilingual (KK, RU, EN) portfolio for Temirlan Islam with strict privacy: zero phone, address, IIN, GPA, zero AI clichés."</em></td></tr>
      <tr><td class="ex-label">Output Used</td><td>Structured 5 HTML5 pages, 4 CSS3 modules (<code>tokens.css</code> warm paper <code>#F8F6F0</code> + Blaugrana <code>#004D98</code>/<code>#A50044</code>), 3 vanilla JS modules, <code>AGENTS.md</code> constraints, and UML specs (<code>use_case.mmd/.puml</code>, <code>component.mmd/.puml</code>).</td></tr>
      <tr><td class="ex-label">Corrections Applied</td><td>Initial draft merged Zhambyl Region with village naming ("Zhambyl Auyl"). Corrected immediately to <strong>Ashybulak (formerly Pioneer)</strong> auyl in Zhambyl District, Zhambyl Region across all EN/RU/KK entries.</td></tr>
      <tr><td class="ex-label">Verification Basis</td><td><code>AGENTS.md</code> privacy/factuality section + <code>test_09_factual_completeness</code> + <code>test_08_zero_placeholders_and_cliches</code>.</td></tr>
    </table>
  </div>

  <div class="ex-card">
    <div class="ex-head">Phase 2 · Initial 5-Page Implementation &amp; Trilingual Core (v1) <span>Google Antigravity + Gemini · Core Build</span></div>
    <table class="ex-table">
      <tr><td class="ex-label">Prompt Summary</td><td>Implemented semantic landmarks, keyboard navigation, guarded <code>localStorage</code> + <code>?lang=</code> state sync, client-side ASCII char-code email reconstruction (<code>js/contact.js</code>), and <code>#hp-website</code> honeypot validation.</td></tr>
      <tr><td class="ex-label">Output Used</td><td>Created all 5 HTML pages, CSS modules, <code>js/i18n.js</code>, <code>js/main.js</code>, and <code>js/contact.js</code> assigning safe <code>textContent</code> only.</td></tr>
      <tr><td class="ex-label">Corrections Applied</td><td>Early sound previews used Web Audio synthesis tones instead of real files and lacked offline <code>file://</code> clipboard fallback; scheduled replacement with student recordings and <code>legacyCopy()</code>.</td></tr>
      <tr><td class="ex-label">Verification Basis</td><td><code>test_01</code>–<code>test_04</code> (UTF-8, landmarks, relative paths, KK/RU/EN parity), <code>test_12_contact_honeypot_and_privacy</code>.</td></tr>
    </table>
  </div>

  <div class="ex-card">
    <div class="ex-head">Phase 3 · Content Refactor, Real MP3s, Links &amp; Scope Pruning <span>Google Antigravity + Gemini · Iterative Refinement</span></div>
    <table class="ex-table">
      <tr><td class="ex-label">Prompt Excerpt</td><td><em>"Move and rename my real MP3 tracks ('assets/audio/tell-me.mp3', 'assets/audio/lokony-volos.mp3')... Update lyrics ('Just seeing your face!...', 'Стереть расстояние и сжечь все мосты...'), add my Unity repo (unity_project-), KBTU, and School #125 links, and remove the asyk mini-game completely."</em></td></tr>
      <tr><td class="ex-label">Output Used</td><td>Replaced Web Audio synth code with HTML5 <code>&lt;audio preload="metadata"&gt;</code> players with auto-pause mutual exclusivity and seek bars; wired verified GitHub/KBTU/125 links; deleted Sprint 2 <code>js/asyk.js</code>, <code>#asyk-section</code>, and <code>.asyk-*</code> rules while preserving biographical mentions of Ashybulak childhood.</td></tr>
      <tr><td class="ex-label">Corrections Applied</td><td>Replaced AI-drafted lyrics with student's exact verses; purged dead <code>js/asyk.js</code> and <code>.asyk-bone</code> selectors across HTML, CSS, UML diagrams, <code>README.md</code>, and <code>tests/test_site.py</code>.</td></tr>
      <tr><td class="ex-label">Verification Basis</td><td><code>test_13_signature_interactions</code>, <code>test_14_required_repository_files</code>, <code>test_15_real_audio_tracks_and_html5_player</code>, Playwright link &amp; audio exclusivity check.</td></tr>
    </table>
  </div>

  <div class="ex-card">
    <div class="ex-head">Phase 4 · Visual Media, Circular Portrait, AI Video &amp; Barça Showcase <span>Google Antigravity + Gemini · Media Integration</span></div>
    <table class="ex-table">
      <tr><td class="ex-label">Prompt Excerpt</td><td><em>"Replace the 4 SVG poster placeholders with real posters (one-piece.jpg, naruto.jpg, bakugan.jpg, interstellar.jpg), add 'Japanese Culture &amp; A 30-Year Dream', embed assets/video/dream-demo.mp4 with KK/RU/EN caption, put circular avatar.jpg on all 5 pages, and add barca-crest.jpg and messi-ucl.jpg to beyond.html."</em></td></tr>
      <tr><td class="ex-label">Output Used</td><td>Normalized filenames (e.g., <code>dream-demo.mp4.mp4</code> &rarr; <code>assets/video/dream-demo.mp4</code>), added sticky circular <code>88×88</code> <code>avatar.jpg</code> across all 5 HTML files, embedded 1280×720 MP4 video, and styled Barça crest (<code>object-fit: contain</code>) + Messi UCL (<code>object-fit: cover</code>).</td></tr>
      <tr><td class="ex-label">Corrections Applied</td><td>Screenshot inspection at <code>1280×800</code> caught initial trophy cropping on Messi's card and caption wrapping mismatch; tuned frame to <code>2:3</code> (<code>center 68%</code>) and updated <code>README.md</code> media attribution and <code>css/tokens.css</code> comment.</td></tr>
      <tr><td class="ex-label">Verification Basis</td><td><code>test_16</code>–<code>test_19</code> + genuine Chromium captures in <code>submission/evidence/</code>.</td></tr>
    </table>
  </div>

  <div class="ex-card">
    <div class="ex-head">Phase 5 · Automated Tests, Browser Matrix &amp; Contrast Audit <span>Google Antigravity + unittest + Playwright Chrome</span></div>
    <table class="ex-table">
      <tr><td class="ex-label">Prompt Summary</td><td>Expanded regression coverage in <code>tests/test_site.py</code> and verified all 5 pages across HTTP desktop/mobile, direct <code>file://</code> URLs, interactive controls, and color palette contrast.</td></tr>
      <tr><td class="ex-label">Output Used</td><td>Built 19 automated <code>unittest</code> checks plus <code>submission/src/run_verification.py</code> sweeping 30 HTTP combos + all 15 <code>file://</code> combos, interactive flows, and 13 color contrast pairs (min 6.73:1).</td></tr>
      <tr><td class="ex-label">Corrections Applied</td><td>Embedded inline SVG <code>TI</code> data-URI favicons in all 5 HTML heads eliminating local <code>404 /favicon.ico</code> errors; fixed test selector mismatch during verification script development.</td></tr>
      <tr><td class="ex-label">Verification Basis</td><td><code>submission/evidence/test_site_output.txt</code> (19/19 OK) + <code>submission/evidence/qa_results.json</code>.</td></tr>
    </table>
  </div>

  <div class="ex-card">
    <div class="ex-head">Phase 6 · Agentic Review &amp; Factuality / Claim Narrowing Audit <span>Google Antigravity + Gemini · Final Audit</span></div>
    <table class="ex-table">
      <tr><td class="ex-label">Prompt Summary</td><td>Eliminated residual robotics phrasing across EN/RU/KK localization strings and fallback HTML, and audited all report claims to match verified evidence without overstatement.</td></tr>
      <tr><td class="ex-label">Output Used</td><td>Replaced robotics phrasing with "Summer assistant (with my brother)" across <code>js/i18n.js</code>, HTML fallbacks, and docs; narrowed blanket WCAG AA wording to observed contrast/ARIA checks; replaced "complete AI logs" wording with "selected excerpts and summaries".</td></tr>
      <tr><td class="ex-label">Verification Basis</td><td><code>test_07_zero_robotics_references</code> + clean privacy grep (<code>24B031046</code> absent from web files/screenshots; raw email absent from HTML/reports).</td></tr>
    </table>
  </div>

  <h2>2. Agentic Code Review Decisions (3 Accepted · 1 Corrected · 1 Rejected)</h2>
  <table>
    <thead><tr><th style="width:95px;">Verdict</th><th style="width:185px;">Finding &amp; Target Files</th><th>Verified Technical Justification &amp; Applied Action</th></tr></thead>
    <tbody>
      <tr><td><span class="tag">ACCEPTED #1</span></td><td><strong>Clipboard Fallback Over <code>file://</code></strong><br><code>js/contact.js</code> (lines 61–89)</td><td><code>navigator.clipboard.writeText()</code> can fail over insecure <code>file://</code> origins. Added <code>legacyCopy()</code> with off-screen <code>&lt;textarea&gt;</code> + <code>document.execCommand("copy")</code>, verified offline &amp; HTTP.</td></tr>
      <tr><td><span class="tag">ACCEPTED #2</span></td><td><strong>No-JS Scroll-Reveal Accessibility</strong><br>All 5 HTML <code>&lt;head&gt;</code> blocks</td><td>Scroll cards start hidden (<code>.reveal &#123; opacity: 0 &#125;</code>) before JS runs. Added <code>&lt;noscript&gt;&lt;style&gt;.reveal&#123;opacity:1!important;transform:none!important;&#125;&lt;/style&gt;&lt;/noscript&gt;</code> in all 5 HTML heads.</td></tr>
      <tr><td><span class="tag">ACCEPTED #3</span></td><td><strong>Address Privacy Guard &amp; SVG Favicon</strong><br><code>tests/test_site.py</code> + 5 HTML files</td><td>Expanded <code>test_06_zero_forbidden_private_info</code> with street/apartment regexes (<code>ул.</code>, <code>көшесі</code>, <code>apt.</code>, <code>кв.</code>) and embedded inline SVG <code>TI</code> favicons preventing <code>404</code> errors.</td></tr>
      <tr><td><span class="tag tag--cor">CORRECTED #1</span></td><td><strong>Origin Naming, Robotics &amp; Stale Comments</strong><br><code>js/i18n.js</code>, HTML, <code>css/tokens.css</code></td><td>Corrected origin wording to Ashybulak (Pioneer), removed leftover robotics strings across EN/RU/KK, and removed stale "(palette only, zero club crests)" CSS comment.</td></tr>
      <tr><td><span class="tag tag--rej">REJECTED #1</span></td><td><strong>Deduplicate Inline <code>&lt;symbol&gt;</code> Mirrors</strong><br>5 HTML files vs. <code>assets/doodles.svg</code></td><td>Review suggested removing inline <code>&lt;svg class="svg-sprite"&gt;</code> mirrors to trim ~1.5 KB/page. <strong>Rejected:</strong> Chromium blocks external <code>&lt;use href="..."&gt;</code> over <code>file://</code> via CORS; keeping inline mirrors preserves full offline rendering.</td></tr>
    </tbody>
  </table>
</body>
</html>
"""


def build_demo_txt(qa: dict) -> str:
    ix = qa["interactions"]
    proj_f = ix["projects"]["filters"]
    bm = ix["beyondMedia"]
    cnt = ix["contact"]
    lp = qa["live_probe"]
    min_ratio = min(c["ratio"] for c in qa["contrast"])
    max_ratio = max(c["ratio"] for c in qa["contrast"])

    return f"""================================================================================
TSIS #01 — PORTFOLIO DEMONSTRATION & AUDITED SUBMISSION METADATA
================================================================================
1. PROJECT & STUDENT METADATA
- Student Name      : Islam Temirlan (Kazakh: Ислам Темірлан)
- Student ID        : 24B031046  (included strictly in submission/ metadata only)
- University/School : Kazakh-British Technical University (KBTU), SITE
- Program & Cohort  : B.Sc. Information Systems, 3rd Year (Cohort 2024–2028)
- Course / Task     : Software Engineering — TSIS #01
- Live HTTPS URL    : https://tmrln.freedev.app
- GitHub Repository : https://github.com/temirlan-islam/TSIS
- Git Branch        : main
- Audited Site SHA  : {AUDITED_FULL_SHA} ({AUDITED_SHORT_SHA})
- Verification Date : December 06, 2026

2. SUBMISSION PACKAGE & REPOSITORY EVIDENCE
- submission/01_Report.pdf        : Full TSIS #01 Engineering Report (T1–T8 + Appendix A)
- submission/03_AI_Evidence.pdf   : Selected AI workflow excerpts & Agentic Code Review
- submission/04_Demo.txt          : Audited demo walkthrough & verification metadata
- submission/src/run_verification.py  : Reproducible test, contrast & Playwright runner
- submission/src/build_submission.py  : Reproducible PDF & demo metadata generator
- submission/evidence/                : Genuine browser captures (HTTP, file://, mobile),
                                        UML renders, File Manager screenshot, and JSON logs

3. LIVE SITE & VERIFIED 5-PAGE ARCHITECTURE (ZERO FRAMEWORKS / ZERO FETCH())
- index.html      : Sticky circular-portrait rail, Ashybulak/120 ENT/KBTU origin, Currently 2x2, Path
- education.html  : Full 6-stage Karpathy timeline, School #125 & KBTU official links, 6 course cards
- projects.html   : Lex Fridman grouped index (5 filter tabs, expandable arch notes, 3 GitHub repos)
- beyond.html     : 4 lazy posters + 1,840+ counter, 30-Yr Dream + AI MP4 video, Barça/Messi, gym,
                    EN/RU lyrics + 2 HTML5 MP3 players (assets/audio/tell-me.mp3, lokony-volos.mp3)
- contact.html    : Click-to-reveal fromCharCode email + copy fallback, validated honeypot form, Privacy

4. EXECUTED VERIFICATION SUMMARY (OBSERVED FROM RUNS)
- Automated suite (python tests/test_site.py): 19 / 19 checks OK in {qa['unittest']['reportedTimeSec']:.3f}s
  (UTF-8, landmarks, 249-key KK/RU/EN parity, 9 Kazakh Cyrillic glyphs, zero PII/GPA,
  zero robotics/clichés, ARIA/motion rules, honeypot/privacy, MP3/MP4/poster/avatar/Barça checks).
- Live HTTP matrix (Playwright Chromium): 30 / 30 combinations (5 pages x kk/ru/en x 1280x800 &
  360x780) -> 0 console/page errors, 0px horizontal overflow, all avatars & landmarks verified.
- Offline direct file:// matrix: 15 / 15 combinations (all 5 pages x kk/ru/en at 1280x800) ->
  0 errors, 0px overflow, inline SVG symbols loaded, ?lang= navigation persistence verified.
- Interactive checks verified:
  * Language switcher updates HTML lang/title and preserves ?lang=kk across navigation (HTTP & file://)
  * Mobile drawer toggles via #menu-toggle and closes cleanly on Escape
  * Project filters return {proj_f['all']['visibleCards']} / {proj_f['game']['visibleCards']} / {proj_f['backend']['visibleCards']} / {proj_f['hardware']['visibleCards']} / {proj_f['algo']['visibleCards']} cards + expandable aria-expanded notes
  * Media verified: 4 posters + Barça/Messi loaded; dream-demo.mp4 ({bm['video']['width']}x{bm['video']['height']}, {bm['video']['duration']}s);
    tell-me.mp3 ({bm['audios'][0]['duration']}s) & lokony-volos.mp3 ({bm['audios'][1]['duration']}s) mutually auto-pause
  * Contact flow: zero raw email on load, localized errors, #hp-website blocks bots, reveal + copy OK
- Color contrast audit (css/tokens.css): 13 / 13 foreground/background pairs pass >= 4.5:1 normal-text
  contrast (range {min_ratio:.2f}:1 to {max_ratio:.2f}:1; 12/13 pass 7.0:1).
- Live HTTPS probe (https://tmrln.freedev.app/): HTTP {lp.get('status')} loaded main/rail DOM cleanly.
- User-reported manual peer review: Uali Nurlybek (tested 3 languages across desktop & 360px mobile).

5. GENUINE SCREENSHOT FILES IN submission/evidence/
- index_en_1280x800_http.png        | education_en_1280x800_http.png    | projects_en_1280x800_http.png
- beyond-posters_en_1280x800_http.png| beyond-media_en_1280x800_http.png | beyond-audio_en_1280x800_http.png
- contact_en_1280x800_http.png (before email reveal) | index_kk_1280x800_file.png (direct file://)
- index_kk_360x780_http.png         | education_en_360x780_http.png     | projects_ru_360x780_http.png
- beyond_en_360x780_http.png        | contact_en_360x780_http.png       | deployment_infinityfree_filemanager.png
- uml_use_case.png                  | uml_component.png

6. DOCUMENTED LIMITATIONS & SECURITY BOUNDARY
- Contact form validates client-side without a server SMTP mail backend (intentional static architecture).
- Google Fonts (Bitter, Golos Text, JetBrains Mono) fall back to system fonts when offline over file://.
- InfinityFree default index2.html placeholder still appears in htdocs/ screenshot and awaits cleanup.
- Accessibility relies on automated contrast, semantic, ARIA, and keyboard checks (no full manual
  screen-reader WCAG 2.1 AA audit performed). No secrets, raw email, phone, IIN, or GPA committed.
================================================================================
"""


def render_pdf(html_text: str, pdf_path: Path, header_label: str, preview_dir: Path, preview_prefix: str):
    footer_tmpl = (
        '<div style="width:100%;font-family:monospace;font-size:8px;color:#524E47;'
        'padding:0 12.5mm;display:flex;justify-content:space-between;">'
        f'<span>{header_label}</span>'
        '<span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span>'
        '</div>'
    )
    tmp_dir = SUBMISSION / "_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    tmp_html = tmp_dir / f"{pdf_path.stem}.html"
    tmp_html.write_text(html_text, encoding="utf-8")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, channel="chrome")
        page = browser.new_page()
        page.goto(tmp_html.as_uri(), wait_until="load", timeout=30000)
        page.wait_for_timeout(450)
        page.pdf(
            path=str(pdf_path),
            format="A4",
            print_background=True,
            display_header_footer=True,
            header_template="<div></div>",
            footer_template=footer_tmpl,
            margin={"top": "13mm", "bottom": "14mm", "left": "12.5mm", "right": "12.5mm"},
        )
        browser.close()

    doc = fitz.open(pdf_path)
    out_pages = []
    for i, pg in enumerate(doc, start=1):
        pix = pg.get_pixmap(dpi=150)
        png = preview_dir / f"{preview_prefix}_p{i:02d}.png"
        pix.save(str(png))
        out_pages.append(png.name)
    doc.close()
    tmp_html.unlink(missing_ok=True)
    print(f"[PDF] {pdf_path.name}: {len(out_pages)} pages -> {out_pages}")


def main():
    qa = json.loads((EVIDENCE / "qa_results.json").read_text(encoding="utf-8"))
    inspect_dir = Path(
        r"C:\Users\Admin\.gemini\antigravity\brain\582fb79b-b700-457d-b2e8-f4d0c18f98c8\scratch\pdf_inspect"
    )
    inspect_dir.mkdir(parents=True, exist_ok=True)
    for old_png in inspect_dir.glob("*.png"):
        old_png.unlink()

    render_pdf(
        build_report_html(qa),
        SUBMISSION / "01_Report.pdf",
        "Islam Temirlan (24B031046) · KBTU SITE · TSIS #01 · https://tmrln.freedev.app",
        inspect_dir,
        "report",
    )
    render_pdf(
        build_ai_evidence_html(),
        SUBMISSION / "03_AI_Evidence.pdf",
        "Islam Temirlan (24B031046) · KBTU SITE · TSIS #01 · AI Workflow Excerpts",
        inspect_dir,
        "ai",
    )
    (SUBMISSION / "04_Demo.txt").write_text(build_demo_txt(qa), encoding="utf-8")
    tmp_dir = SUBMISSION / "_tmp"
    if tmp_dir.exists() and not any(tmp_dir.iterdir()):
        tmp_dir.rmdir()
    print("[OK] Generated submission/01_Report.pdf, submission/03_AI_Evidence.pdf, and submission/04_Demo.txt")


if __name__ == "__main__":
    main()
