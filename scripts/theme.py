"""Portfolio design tokens and the blueprint sheet every README asset is drawn on.

Tokens are copied from `:root` in the Portfolio repo's index.css ("Field Workbench").
"""

from __future__ import annotations

import base64
from pathlib import Path

BG, SURFACE, INK, PAPER = "#f2f2f3", "#e9e9ea", "#1d1f20", "#fafafb"
A100, A200, A300, A400, A500, A600, A700, A800, A900 = (
    "#eef6ff", "#d6ebff", "#b5d9fd", "#94bce3", "#749dc4", "#597ea3", "#416180", "#2c455d", "#1d2d3d",
)
ACCENT = "#5980a6"
N100, N200, N300, N400, N500, N700 = "#f5f5f8", "#e7e7ea", "#d4d4d7", "#b7b7ba", "#98989b", "#5d5d60"
CREAM = "#eadcc0"
LEAF300, LEAF400, LEAF500, LEAF600 = "#b8c8a6", "#93ab86", "#6e8c68", "#4e6b52"

FONTS = Path(__file__).parent / "fonts"
FACES = [("Barlow Condensed", 600, "barlow-condensed-600.woff2"), ("Barlow", 500, "barlow-500.woff2")]


def font_css(faces: int = 2) -> str:
    """Barlow embedded as data URIs: an SVG inside <img> may not fetch anything."""
    css = ""
    for family, weight, name in FACES[:faces]:
        data = base64.b64encode((FONTS / name).read_bytes()).decode()
        css += f"@font-face{{font-family:'{family}';font-weight:{weight};font-display:swap;src:url(data:font/woff2;base64,{data})}}"
    return css + (
        "text{font:500 13px Barlow,system-ui,sans-serif;fill:" + N700 + "}"
        ".h{font:600 20px 'Barlow Condensed','Arial Narrow',system-ui,sans-serif;fill:" + INK + ";letter-spacing:.02em}"
        ".k{font-size:12px;letter-spacing:.1em}.a{fill:" + A700 + "}"
        "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
    )


def corners(x: float, y: float, w: float, h: float, s: int = 6) -> str:
    """The four "+" registration marks every blueprint frame wears."""
    d = "".join(f"M{cx - s} {cy}h{2 * s}M{cx} {cy - s}v{2 * s}" for cx in (x, x + w) for cy in (y, y + h))
    return f'<path d="{d}" stroke="{INK}" stroke-opacity=".62" fill="none"/>'


def sheet(w: int, h: int, title: str, desc: str, body: str, css: str = "", bar: tuple[str, str, str] | None = None) -> str:
    """A window on the desk grid: optional (id, title, right-hand note) title bar, frame and corner marks."""
    m = 10
    head = ""
    if bar:
        wid, name, note = bar
        glyphs = "".join(
            f'<path d="M{x} 21.5h15v15h-15z" fill="none" stroke="{N400}"/><path d="{d}" stroke="{N700}" fill="none"/>'
            for x, d in ((24, "M29 26.5l5 5m0-5l-5 5"), (45, "M49.500 29h6"), (66, "M70.500 29h6m-3-3v6"))
        )
        head = (
            f'<path d="M{m} 48.500H{w - m}" stroke="{INK}" stroke-opacity=".16"/>{glyphs}'
            f'<text x="94" y="33.500" class="k a">{wid}</text><text x="{94 + len(wid) * 8.7:.0f}" y="35" class="h">{name}</text>'
            f'<text x="{w - 26}" y="33.500" text-anchor="end" class="k">{note}</text>'
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d">\n'
        f'<title id="t">{title}</title><desc id="d">{desc}</desc>\n<style>{(font_css() + css).replace("<", "&lt;")}</style>\n'
        f'<defs><pattern id="g" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="{INK}" stroke-opacity=".06"/></pattern></defs>\n'
        f'<rect width="{w}" height="{h}" fill="{BG}"/><rect width="{w}" height="{h}" fill="url(#g)"/>'
        f'<rect x="{m}" y="{m}" width="{w - 2 * m}" height="{h - 2 * m}" fill="{PAPER}" stroke="{INK}" stroke-opacity=".16"/>\n'
        f"{head}\n{body}\n{corners(m, m, w - 2 * m, h - 2 * m)}\n</svg>\n"
    ).replace(".500", ".5")
