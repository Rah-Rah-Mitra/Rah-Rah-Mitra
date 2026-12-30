"""The README's flat sheets: hero dossier, link buttons and the registry of numbers."""

from __future__ import annotations

from datetime import date

import theme as T
from lettering import hung_name

STACK = (
    ("Systems", "Rust, Tokio, Axum, SQLx, Rusqlite, Clap"),
    ("Python / API", "Python, FastAPI, Pydantic, aiohttp, uv"),
    ("AI / OCR / CV", "OpenCV, Pillow, pypdfium2, ONNX, Ultralytics, Hailo"),
    ("Frontend", "TypeScript, React, Vite, Tailwind, PostCSS"),
    ("Data", "Jupyter, GeoPandas, NetworkX, Matplotlib, NumPy"),
    ("Tooling", "Docker / Compose, Shell, PowerShell, PlatformIO, Arduino / C++"),
)

def hero() -> str:
    name, css = hung_name(30, 1070, 94, 24)
    body = (
        f'<text x="40" y="76" class="k a">W / ORIGIN — POSITIONING</text>{name}'
        f'<text x="40" y="329" class="role">OPTIMISATION &amp; AI SYSTEMS ENGINEER · ISE × CS × MATHEMATICS</text>'
        f'<text x="1060" y="327" text-anchor="end" class="k">INTELLIGENT SYSTEMS, MADE OPERATIONAL.</text>'
        f'<path d="M10 350.5h1080" stroke="{T.INK}" stroke-opacity=".16"/>'
        f'<text x="26" y="369" class="k">SHEET WIN-01 · RM FIELD WORKBENCH</text><text x="1074" y="369" text-anchor="end" class="k">SINGAPORE · 1.29°N 103.85°E</text>'
    )
    css += ".role{font:600 23px 'Barlow Condensed','Arial Narrow',sans-serif;fill:" + T.A700 + ";letter-spacing:.02em}"
    return T.sheet(1100, 390, "Rahul Mitra", "The name RAHUL MITRA hangs from a cable, each letter a working mechanism: rack and pinion, toggle press, rack lift, "
                   "roller chain, twin engine, five-bar linkage, lead screw, beam engine, planetary gearbox and pendulum. Optimisation and AI systems engineer.",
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
