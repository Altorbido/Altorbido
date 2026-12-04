"""Build the animated profile SVGs (light and dark) into ../assets.

GitHub renders README images as <img>, so the SVGs can't run scripts or fetch web
fonts: everything here is CSS keyframes and SMIL, with a system font stack. The
one exception is the wordmark face (Fira Sans ExtraBold, like the Hedgehog site),
embedded as a data URI. It is cut down to just the wordmark letters:

    pyftsubset FiraSans-ExtraBold.ttf --text="Hesham Hazemhedgehog" --flavor=woff \\
        --layout-features=kern,liga --no-hinting --desubroutinize \\
        --output-file=fonts/fira-sans-800-wordmark.woff

Fira Sans is under the SIL Open Font License; see fonts/OFL.txt.
Run: python scripts/build.py
"""

from __future__ import annotations

import base64
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
WORDMARK_FONT = ROOT / "fonts" / "fira-sans-800-wordmark.woff"


def wordmark_face() -> str:
    """@font-face for the embedded wordmark font, plus the class that uses it."""
    data = base64.b64encode(WORDMARK_FONT.read_bytes()).decode("ascii")
    return (
        "@font-face { font-family: 'Hedgehog Wordmark'; font-weight: 800; "
        f"src: url(data:font/woff;base64,{data}) format('woff'); }}\n"
        f".wm {{ font-family: 'Hedgehog Wordmark', {FONT}; font-weight: 800; }}"
    )

THEMES = {
    "light": {
        "bg": "#ffffff", "border": "#e3e8ee", "ink": "#0a2540", "ink2": "#425466",
        "ink3": "#8792a2", "accent": "#635bff", "eyebrow": "#635bff",
        "now": "#8792a2", "plan": "#635bff", "tile": "#f6f9fc", "grid": "#edf1f5",
        "pill": "#f6f9fc",
    },
    "dark": {
        "bg": "#0a2540", "border": "#1d3a5c", "ink": "#ffffff", "ink2": "#adbdcc",
        "ink3": "#7a8ba3", "accent": "#8b85ff", "eyebrow": "#80e9ff",
        "now": "#6b7a90", "plan": "#8b85ff", "tile": "#0f2d4d", "grid": "#16365a",
        "pill": "#0f2d4d",
    },
}

# Gradient blobs, green-led like the Hedgehog site: (colour, cx, cy, r, drift x, drift y, s)
BLOBS = [
    ("#8fe3ff", 860, 60, 230, 170, 90, 11),
    ("#12c98f", 1100, 260, 220, -200, -80, 13),
    ("#3fd0c9", 760, 300, 170, 190, -90, 10),
    ("#b6f36a", 1000, 340, 190, -150, -110, 15),
    ("#635bff", 1180, 80, 200, -190, 110, 12),
]

REDUCED = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"


def svg(width: int, height: int, title: str, body: str, style: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}" '
        f'font-family="{FONT}">\n<title>{escape(title)}</title>\n'
        f"<style>\n{style}\n{REDUCED}\n</style>\n{body}\n</svg>\n"
    )


def fade_up(name: str = "up") -> str:
    return (f"@keyframes {name} {{ from {{ opacity: 0; transform: translateY(14px); }} "
            f"to {{ opacity: 1; transform: none; }} }}")


# ------------------------------------------------------------------ banner

def banner(t: dict[str, str]) -> str:
    w, h = 1200, 340
    band = "720,0 1200,0 1200,340 630,340"
    blobs = []
    keyframes = []
    for i, (color, cx, cy, r, dx, dy, secs) in enumerate(BLOBS):
        keyframes.append(
            f"@keyframes drift{i} {{ 0% {{ transform: translate(0, 0); }} "
            f"50% {{ transform: translate({dx}px, {dy}px); }} "
            f"100% {{ transform: translate(0, 0); }} }}\n"
            f".b{i} {{ animation: drift{i} {secs}s ease-in-out infinite; }}"
        )
        blobs.append(f'<circle class="b{i}" cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>')

    # A diminishing-returns curve drawn across the gradient: Hedgehog's whole idea.
    curve = ("M 760 292 C 840 280, 900 220, 960 168 S 1060 92, 1150 78")
    style = f"""
{wordmark_face()}
{fade_up()}
{chr(10).join(keyframes)}
@keyframes draw {{ from {{ stroke-dashoffset: 1; }} to {{ stroke-dashoffset: 0; }} }}
@keyframes pop {{ from {{ opacity: 0; transform: scale(.4); }} to {{ opacity: 1; transform: none; }} }}
@keyframes caret {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
.eyebrow {{ animation: up .7s ease-out both; }}
.sub1 {{ animation: up .7s .9s ease-out both; }}
.sub2 {{ animation: up .7s 1.05s ease-out both; }}
.links {{ animation: up .7s 1.3s ease-out both; }}
.curve {{ stroke-dasharray: 1; animation: draw 2.2s 0.6s cubic-bezier(.6,0,.2,1) both; }}
.dot {{ transform-box: fill-box; transform-origin: center; }}
.d1 {{ animation: pop .45s 1.6s ease-out both; }}
.d2 {{ animation: pop .45s 2.3s ease-out both; }}
.caret {{ animation: caret 1.1s 1.4s steps(1) infinite; }}
"""
    body = f"""
<defs>
  <clipPath id="card"><rect width="{w}" height="{h}" rx="24"/></clipPath>
  <clipPath id="band"><polygon points="{band}"/></clipPath>
  <filter id="blur" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="55"/>
  </filter>
  <clipPath id="wipe">
    <rect x="40" y="96" width="0" height="110">
      <animate attributeName="width" from="0" to="760" begin="0.25s" dur="1.1s"
               fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".6 0 .2 1"/>
    </rect>
  </clipPath>
</defs>
<g clip-path="url(#card)">
  <rect width="{w}" height="{h}" fill="{t['bg']}"/>
  <g clip-path="url(#band)">
    <rect x="600" width="600" height="{h}" fill="#1fc99a"/>
    <g filter="url(#blur)">{''.join(blobs)}</g>
    <g stroke="#ffffff" stroke-opacity=".16" stroke-width="1">
      <line x1="600" y1="110" x2="1200" y2="110"/><line x1="600" y1="200" x2="1200" y2="200"/>
      <line x1="600" y1="290" x2="1200" y2="290"/>
    </g>
    <path class="curve" d="{curve}" pathLength="1" fill="none" stroke="#ffffff"
          stroke-width="4" stroke-linecap="round"/>
    <circle class="dot d1" cx="960" cy="168" r="8" fill="#ffffff"/>
    <circle class="dot d2" cx="1080" cy="96" r="8" fill="#0a2540" stroke="#ffffff" stroke-width="3"/>
  </g>
</g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="23.5" fill="none" stroke="{t['border']}"/>

<text class="eyebrow" x="64" y="92" fill="{t['eyebrow']}" font-size="15" font-weight="700"
      letter-spacing="2.4">GROWTH ENGINEER</text>
<g clip-path="url(#wipe)">
  <text class="wm" x="60" y="176" fill="{t['ink']}" font-size="80"
        letter-spacing="-3">Hesham Hazem</text>
</g>
<text class="sub1" x="64" y="226" fill="{t['ink2']}" font-size="23">I build tools that help businesses</text>
<text class="sub2" x="64" y="258" fill="{t['ink2']}" font-size="23">scale ad spend profitably.<tspan class="caret" fill="{t['accent']}" font-weight="300"> |</tspan></text>
<text class="links" x="64" y="300" fill="{t['ink3']}" font-size="15" font-weight="500">Paid media  ·  Python  ·  Budget optimization</text>
"""
    return svg(w, h, "Hesham Hazem, growth engineer", body, style)


# ------------------------------------------------------------------ featured project

# No figures on the profile: the card explains the idea instead of quoting demo results.
TILES = [
    ("Response curves", "Hill and log models,", "with carry-over"),
    ("Guardrailed plans", "limits per campaign,", "no wild jumps"),
    ("Agency ready", "client workspaces", "and client logins"),
]


def featured(t: dict[str, str]) -> str:
    w, h = 1200, 440
    left = 64
    x0, y0, x1 = 770, 380, 1136  # chart origin and right edge

    tiles = []
    for i, (title, l1, l2) in enumerate(TILES):
        x = left + i * 196
        d = 0.9 + i * 0.15
        tiles.append(
            f'<g class="up" style="animation-delay:{d:.2f}s">'
            f'<rect x="{x}" y="272" width="180" height="104" rx="12" fill="{t["tile"]}" '
            f'stroke="{t["border"]}"/>'
            f'<text x="{x + 18}" y="308" fill="{t["ink"]}" font-size="17" font-weight="650">'
            f'{escape(title)}</text>'
            f'<text x="{x + 18}" y="334" fill="{t["ink3"]}" font-size="13">{escape(l1)}</text>'
            f'<text x="{x + 18}" y="352" fill="{t["ink3"]}" font-size="13">{escape(l2)}</text></g>'
        )

    # Two campaigns: one already flat (saturated), one still climbing.
    flat = f"M{x0} {y0} C {x0 + 30} 230, {x0 + 90} 150, {x1} 140"
    steep = f"M{x0} {y0} C {x0 + 160} {y0 - 2}, {x0 + 270} 330, {x1} 190"

    def mover(path: str, color: str, start: float, end: float, ring: bool) -> str:
        fill = t["bg"] if ring else color
        return (
            f'<circle r="8" fill="{fill}" stroke="{color}" stroke-width="3">'
            # On its curve from the first frame; waits for the curves to draw, then slides.
            f'<animateMotion path="{path}" begin="0s" dur="3s" fill="freeze" '
            f'calcMode="spline" keyPoints="{start};{start};{end}" keyTimes="0;.47;1" '
            f'keySplines="0 0 1 1;.5 0 .2 1"/>'
            f'</circle>'
        )

    style = f"""
{wordmark_face()}
{fade_up()}
@keyframes fade {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
@keyframes draw {{ from {{ stroke-dashoffset: 1; }} to {{ stroke-dashoffset: 0; }} }}
.up {{ animation: up .7s ease-out both; }}
.fade {{ animation: fade .6s ease-out both; }}
.curve {{ stroke-dasharray: 1; animation: draw 1.4s cubic-bezier(.6,0,.2,1) both; }}
"""
    body = f"""
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="23.5" fill="{t['bg']}" stroke="{t['border']}"/>
<text class="up" x="{left}" y="78" fill="{t['eyebrow']}" font-size="14" font-weight="700" letter-spacing="2.2">FEATURED PROJECT</text>
<text class="up" style="animation-delay:.1s" x="{left}" y="128" fill="{t['ink']}" font-size="50" letter-spacing="-2"><tspan class="wm">hedgehog</tspan></text>
<g class="up" style="animation-delay:.25s" fill="{t['ink2']}" font-size="18">
  <text x="{left}" y="170">Finds where the next ad dollar works hardest. It fits a</text>
  <text x="{left}" y="196">diminishing-returns curve to every Meta, Google and TikTok</text>
  <text x="{left}" y="222">campaign and re-splits the daily budget to match.</text>
</g>
{''.join(tiles)}
<text class="up" style="animation-delay:1.4s" x="{left}" y="410" fill="{t['accent']}" font-size="15" font-weight="600">View the repository  →</text>

<g class="fade" style="animation-delay:.3s">
  <text x="{x0}" y="78" fill="{t['ink']}" font-size="15" font-weight="600">How it decides</text>
  <rect x="{x0}" y="92" width="10" height="10" rx="3" fill="{t['now']}"/>
  <text x="{x0 + 16}" y="101" fill="{t['ink3']}" font-size="12.5">Saturated campaign</text>
  <rect x="{x0 + 150}" y="92" width="10" height="10" rx="3" fill="{t['plan']}"/>
  <text x="{x0 + 166}" y="101" fill="{t['ink3']}" font-size="12.5">Room to grow</text>
  <path d="M{x0} 124 V{y0} H{x1}" fill="none" stroke="{t['grid']}" stroke-width="2"/>
  <text x="{x1}" y="{y0 + 22}" text-anchor="end" fill="{t['ink3']}" font-size="12">Spend</text>
  <text x="{x0 - 10}" y="132" text-anchor="end" fill="{t['ink3']}" font-size="12">Return</text>
</g>
<path class="curve" style="animation-delay:.5s" d="{flat}" pathLength="1" fill="none" stroke="{t['now']}" stroke-width="3.5" stroke-linecap="round"/>
<path class="curve" style="animation-delay:.7s" d="{steep}" pathLength="1" fill="none" stroke="{t['plan']}" stroke-width="3.5" stroke-linecap="round"/>
{mover(flat, t['now'], 0.78, 0.5, ring=False)}
{mover(steep, t['plan'], 0.42, 0.72, ring=True)}
<text class="fade" style="animation-delay:2.2s" x="{x0}" y="410" fill="{t['ink3']}" font-size="12">Budget moves from flat curves to steep ones.</text>
"""
    return svg(w, h, "Featured project: Hedgehog, budget reallocation for paid media", body, style)


# ------------------------------------------------------------------ toolkit

TOOLKIT = [
    ("Engineering", ["Python", "FastAPI", "pandas", "NumPy", "SciPy", "SQLAlchemy",
                     "Alembic", "HTMX", "Plotly", "pytest"]),
    ("Growth", ["Meta Ads", "Google Ads", "TikTok Ads", "Tracking & attribution",
                "Budget allocation", "Creative testing"]),
]


def toolkit(t: dict[str, str]) -> str:
    w = 1200
    rows = []
    y = 104
    n = 0
    for label, items in TOOLKIT:
        rows.append(f'<text class="fade" x="64" y="{y + 22}" fill="{t["ink3"]}" font-size="13" '
                    f'font-weight="600" letter-spacing="1.4">{label.upper()}</text>')
        x = 210
        for item in items:
            pw = len(item) * 8.1 + 32
            if x + pw > w - 64:
                x, y = 210, y + 48
            d = 0.2 + n * 0.05
            rows.append(
                f'<g class="up" style="animation-delay:{d:.2f}s">'
                f'<rect x="{x}" y="{y}" width="{pw:.0f}" height="34" rx="17" fill="{t["pill"]}" '
                f'stroke="{t["border"]}"/>'
                f'<text x="{x + pw / 2:.0f}" y="{y + 22}" text-anchor="middle" fill="{t["ink"]}" '
                f'font-size="14.5" font-weight="500">{escape(item)}</text></g>'
            )
            x += pw + 10
            n += 1
        y += 60
    h = y + 28
    style = f"""
{fade_up()}
@keyframes fade {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
.up {{ animation: up .55s ease-out both; }}
.fade {{ animation: fade .6s ease-out both; }}
"""
    body = f"""
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="23.5" fill="{t['bg']}" stroke="{t['border']}"/>
<text class="up" x="64" y="70" fill="{t['eyebrow']}" font-size="14" font-weight="700" letter-spacing="2.2">TOOLKIT</text>
{''.join(rows)}
"""
    return svg(w, h, "Toolkit: engineering and growth", body, style)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for theme, colors in THEMES.items():
        for name, build in (("banner", banner), ("hedgehog", featured), ("toolkit", toolkit)):
            path = OUT / f"{name}-{theme}.svg"
            path.write_text(build(colors), encoding="utf-8")
            print(f"wrote {path.relative_to(OUT.parent)}")


if __name__ == "__main__":
    main()
