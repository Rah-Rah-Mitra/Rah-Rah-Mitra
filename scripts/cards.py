"""The README's flat sheets: hero dossier, link buttons and the registry of numbers."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import theme as T

MECHANISMS = json.loads((Path(__file__).parent / "mechanisms.json").read_text(encoding="utf-8"))

STACK = (
    ("Systems", "Rust, Tokio, Axum, SQLx, Rusqlite, Clap"),
    ("Python / API", "Python, FastAPI, Pydantic, aiohttp, uv"),
    ("AI / OCR / CV", "OpenCV, Pillow, pypdfium2, ONNX, Ultralytics, Hailo"),
    ("Frontend", "TypeScript, React, Vite, Tailwind, PostCSS"),
    ("Data", "Jupyter, GeoPandas, NetworkX, Matplotlib, NumPy"),
    ("Tooling", "Docker / Compose, Shell, PowerShell, PlatformIO, Arduino / C++"),
)

# SMIL ignores prefers-reduced-motion, so moving drawings carry a still twin and CSS picks one.
MOTION = ".still{display:none}@media(prefers-reduced-motion:reduce){.still{display:inline}.live{display:none}}"


def hero() -> str:
    # cable between two anchors; cards hang from it on spreader bars and swing a little
    def cable(x: float) -> float:
        t = (x - 560) / 510
        return 78 + 4 * 26 * t * (1 - t)

    cards = ""
    for i, (key, x, dur, view) in enumerate((("EN-04", 652, 4, "55 8 210 210"), ("MT-01", 818, 5, "40 26 180 180"), ("PU-03", 984, 9, "72 12 182 184"))):
        y, part = cable(x), MECHANISMS[key]
        name = part["name"].replace(" indexing", "").replace(" 4:1", "").upper()
        drawing = f'<g class="live">{part["live"].replace("DUR", f"{dur}s")}</g><g class="still">{part["still"]}</g>'
        cards += (
            f'<g transform="translate({x} {y:.1f})"><g class="swing" style="animation-delay:-{i * 1.7:.1f}s">'
            f'<path d="M-22 20L0 4L22 20" fill="none" stroke="{T.N500}"/><circle r="4.5" fill="{T.PAPER}" stroke="{T.A700}" stroke-width="1.5"/><circle r="1.5" fill="{T.A700}"/>'
            f'<path d="M-76 20h152v186h-152z" fill="{T.PAPER}" stroke="{T.INK}" stroke-opacity=".22"/><path d="M-76 178h152" stroke="{T.INK}" stroke-opacity=".16"/>'
            f'<svg x="-72" y="24" width="144" height="150" viewBox="{view}">{drawing}</svg>'
            f'<text x="-66" y="196" class="f">FIG. 0{i + 1} — {name}</text>{T.corners(-76, 20, 152, 186, 5)}</g></g>'
        )
    rope = "M560 78Q815 130 1070 78"
    body = (
        f'<path d="M10 330.5h1080" stroke="{T.INK}" stroke-opacity=".16"/>'
        f'<text x="40" y="96" class="k a">W / ORIGIN — POSITIONING</text><path d="M40 110.5h470" stroke="{T.INK}" stroke-opacity=".16"/>'
        f'<text x="38" y="182" class="name">RAHUL MITRA</text>'
        f'<text x="40" y="218" class="role">OPTIMISATION &amp; AI SYSTEMS ENGINEER</text><text x="40" y="243" class="role">ISE × CS × MATHEMATICS</text>'
        f'<text x="40" y="282" class="k">INTELLIGENT SYSTEMS, MADE OPERATIONAL.</text>'
        f'<path d="{rope}" fill="none" stroke="{T.A700}" stroke-width="1.5"/>'
        f'<path d="M560 66v24M548 78h24M1070 66v24M1058 78h24" stroke="{T.N500}"/>'
        f'<g class="live"><path d="M-8-9h16v7h-16z" fill="{T.A700}"><animateMotion dur="26s" repeatCount="indefinite" calcMode="linear" keyPoints="0.03;0.97;0.03" keyTimes="0;0.5;1" path="{rope}"/></path></g>'
        f'{cards}<text x="26" y="349" class="k">SHEET WIN-01 · RM FIELD WORKBENCH</text><text x="1074" y="349" text-anchor="end" class="k">SINGAPORE · 1.29°N 103.85°E</text>'
    )
    css = (MOTION + ".name{font:600 78px 'Barlow Condensed','Arial Narrow',sans-serif;fill:" + T.INK + "}"
           ".role{font:600 23px 'Barlow Condensed','Arial Narrow',sans-serif;fill:" + T.A700 + ";letter-spacing:.02em}.f{font-size:10px;letter-spacing:.06em}"
           ".swing{animation:sw 5.2s ease-in-out infinite alternate}@keyframes sw{from{transform:rotate(-1.4deg)}to{transform:rotate(1.4deg)}}")
    return T.sheet(1100, 370, "Rahul Mitra", "Optimisation and AI systems engineer. Three mechanisms from the portfolio's geometry library hang from a cable.",
                   body, css, ("DOSSIER · WIN-01", "HOME / DOSSIER", "FIELD WORKBENCH"))


def link(label: str, icon: str, primary: bool = False) -> str:
    fill, ink, edge = (T.A700, "#fff", T.A700) if primary else (T.PAPER, T.INK, T.N400)
    w = round(74 + len(label) * 9.6)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 48" width="{w}" height="48" role="img" aria-label="{label}"><style>{T.font_css(1)}'
        f'text.b{{font:600 18px \'Barlow Condensed\',\'Arial Narrow\',sans-serif;letter-spacing:.05em;fill:{ink}}}.lamp{{animation:l 2.4s steps(2) infinite}}@keyframes l{{50%{{opacity:.25}}}}</style>'
        f'<path d="M6.5 6.5h{w - 13}v35h-{w - 13}z" fill="{fill}" stroke="{edge}"/>{T.corners(6.5, 6.5, w - 13, 35, 5)}'
        f'<path transform="translate(18 14)scale(.84)" d="{icon}" fill="none" stroke="{ink}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<text class="b" x="47" y="30.500">{label.upper()}</text><path class="lamp" d="M{w - 21} 21h6v6h-6z" fill="{T.A300 if primary else T.ACCENT}"/></svg>\n'
    ).replace(".500", ".5")


LINKS = {
    "link-portfolio": ("Portfolio", "M3 10.500L12 3l9 7.500M5 9v11h14V9M10 20v-6h4v6".replace(".500", ".5"), True),
    "link-linkedin": ("LinkedIn", "M4 9v11M4 4v.5M10 20V9M10 14a5 5 0 0 1 10 0v6"),
    "link-github": ("GitHub", "M8 6l-6 6 6 6M16 6l6 6-6 6M14 3l-4 18"),
}


def registry(total: int, days: dict[str, int], profile: dict[str, int]) -> str:
    rows = ((f"{total:,}", "CONTRIBUTIONS, LAST YEAR"), (f"{sum(n > 0 for n in days.values())}", "DAYS BUILT IN TOWN"),
            (str(profile["repos"]), "PUBLIC PROJECTS"), (str(profile["stars"]), "STARS"), (str(profile["followers"]), "FOLLOWERS"))
    left = "".join(f'<text x="44" y="{102 + i * 41}" class="num">{v}</text><text x="146" y="{99 + i * 41}" class="k">{k}</text><path d="M34 {114.5 + i * 41}h340" stroke="{T.INK}" stroke-opacity=".16"/>'
                   for i, (v, k) in enumerate(rows))
    right = ""
    for i, (group, tools) in enumerate(STACK):
        y = 98 + i * 34
        right += f'<text x="414" y="{y}" class="k a">{group.upper()}</text><text x="546" y="{y}" class="tool">{tools.replace(", ", "  ·  ")}</text><path d="M414 {y + 12.5}h652" stroke="{T.INK}" stroke-opacity=".16"/>'

    # weekly bars on one baseline, the flat reading of the town above, with a trolley surveying them
    weeks: list[int] = []
    for iso, n in days.items():
        if date.fromisoformat(iso).weekday() == 6 or not weeks:  # GitHub's weeks start on Sunday
            weeks.append(0)
        weeks[-1] += n
    base, tall, x0, pitch = 416, 74, 34, 1032 / len(weeks)
    peak = max(weeks) or 1
    bars = "".join(f"M{x0 + i * pitch:.1f} {base}v-{n / peak * tall:.1f}h{pitch - 4:.1f}V{base}z" for i, n in enumerate(weeks) if n)
    top = weeks.index(max(weeks))
    side = "end" if top > len(weeks) / 2 else "start"
    chart = (
        f'<text x="34" y="318" class="k a">WEEKLY OUTPUT, README BOT EXCLUDED</text><path d="{bars}" fill="{T.A400}"/><path d="M34 {base}.5h1032" stroke="{T.INK}" stroke-opacity=".4"/>'
        f'<path d="M34 330.500h1032" stroke="{T.A700}" stroke-width="1.5"/>'.replace(".500", ".5") +
        f'<text x="{x0 + top * pitch + (-8 if side == "end" else pitch + 4):.1f}" y="{base - tall + 14}" text-anchor="{side}" class="k">PEAK {peak} / WEEK</text>'
        f'<g class="trolley"><path d="M-9 325h18v11h-18z" fill="{T.A700}"/><path d="M0 336V{base}" stroke="{T.A700}" stroke-dasharray="3 3"/></g>'
    )
    css = (".num{font:600 28px 'Barlow Condensed','Arial Narrow',sans-serif;fill:" + T.INK + "}.tool{font-size:14.5px;fill:" + T.INK + "}"
           ".trolley{transform:translateX(550px);animation:tr 40s ease-in-out infinite alternate}@keyframes tr{from{transform:translateX(44px)}to{transform:translateX(1056px)}}")
    return T.sheet(1100, 442, "Registry", f"{total:,} contributions in the last year, {profile['repos']} public projects. Busiest week: {peak} contributions.",
                   left + right + chart, css, ("REGISTRY · WIN-03", "NUMBERS &amp; TOOLS", "REBUILT FROM GITHUB"))
