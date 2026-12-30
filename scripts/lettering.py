"""RAHUL MITRA, spelled by ten working mechanisms, drawn as line work.

Each letter is a machine from the portfolio's PGA mechanism library, redrawn so that its frame and
moving parts make the letterform at every instant. The drafting style, gear profiles, meshing and
the circle-circle linkage solve are ported from design/mockups/pga-*.js. A part is rigid: its drawing
never changes, only its pose, baked over one period and played back with CSS, so reduced motion
leaves frame 0.

Letter cells are 150 high with the baseline at y = 150; y points down and angles turn clockwise.
"""

from __future__ import annotations

import math
from typing import Callable

import theme as T

H = 150
FRAMES = 24
INK, FAINT, ACCENT = T.INK, T.N400, T.ACCENT
Pose = tuple[float, ...]  # x, y, degrees[, stretch along x]
Point = tuple[float, float]


def num(v: float) -> str:
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return s.replace("0.", ".", 1) if abs(v) < 1 else s


def polar(c: Point, r: float, a: float) -> Point:
    return c[0] + r * math.cos(a), c[1] + r * math.sin(a)


def meet(a: Point, ra: float, b: Point, rb: float, side: int) -> Point:
    """Where two links of fixed length join: circle-circle intersection on the chosen side of a-b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy)
    k = (ra * ra - rb * rb + d * d) / (2 * d)
    h = math.sqrt(ra * ra - k * k)  # a linkage that cannot close fails here
    return a[0] + (k * dx - side * h * dy) / d, a[1] + (k * dy + side * h * dx) / d


# -- drafting: ink outlines over paper, so nearer parts hide the ones behind -------------------------

def shape(d: str, w: float = 1.7, edge: str = INK) -> str:
    return f'<path d="{d}" fill="{T.PAPER}" fill-rule="evenodd" stroke="{edge}" stroke-width="{num(w)}"/>'


def line(d: str, w: float = 1.2, color: str = INK, extra: str = "") -> str:
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{num(w)}"{extra}/>'


def ghost(d: str) -> str:
    """Construction line."""
    return line(d, 0.9, FAINT, ' stroke-dasharray="3 3"')


def box(x: float, y: float, w: float, h: float, ink: float = 1.7) -> str:
    return shape(f"M{num(x)} {num(y)}h{num(w)}v{num(h)}h{num(-w)}z", ink)


def pin(c: Point = (0, 0), r: float = 3.6) -> str:
    """Hinge: an open pin."""
    return f'<circle cx="{num(c[0])}" cy="{num(c[1])}" r="{num(r)}" fill="{T.PAPER}" stroke="{INK}" stroke-width="1.3"/><circle cx="{num(c[0])}" cy="{num(c[1])}" r="1" fill="{INK}"/>'


def dot(c: Point = (0, 0), r: float = 3.6) -> str:
    """The pin that drives or is driven."""
    return f'<circle cx="{num(c[0])}" cy="{num(c[1])}" r="{num(r)}" fill="{ACCENT}"/>'


def bar(length: float, w: float) -> str:
    """A link lying along +x from its pivot at the origin, with rounded eyes."""
    h = w / 2
    return shape(f"M0-{num(h)}H{num(length)}A{num(h)} {num(h)} 0 0 1 {num(length)} {num(h)}H0A{num(h)} {num(h)} 0 0 1 0-{num(h)}z")


def ring(r: float) -> str:
    return f"M{num(r)} 0A{num(r)} {num(r)} 0 1 0-{num(r)} 0A{num(r)} {num(r)} 0 1 0 {num(r)} 0z"


def teeth(r: float, n: int, phase: float = 0, inward: bool = False) -> str:
    """Gear outline on pitch radius r. A tooth points along +x at phase 0."""
    m = 2 * r / n
    root, tip = (r + m, r - 0.8 * m) if inward else (r - m, r + 0.8 * m)
    half = math.pi / n / 2
    points = []
    for i in range(n):
        a = phase + i * math.tau / n
        points += [polar((0, 0), root, a - 1.55 * half), polar((0, 0), tip, a - 0.65 * half), polar((0, 0), tip, a + 0.65 * half), polar((0, 0), root, a + 1.55 * half)]
    return "M" + "L".join(f"{num(x)} {num(y)}" for x, y in points) + "z"


def gear(r: float, n: int, hole: float = 0, phase: float = 0, w: float = 1.7) -> str:
    return shape(teeth(r, n, phase) + (ring(hole) if hole else ""), w)


def spokes(r: float, n: int, w: float = 1.2, color: str = INK) -> str:
    return line("".join(f"M0 0L{num(x)} {num(y)}" for x, y in (polar((0, 0), r, i * math.tau / n) for i in range(n))), w, color)


def rack(x: float, y0: float, y1: float, pitch: float, side: int, gap_at: float, h: float) -> str:
    """Teeth on a vertical edge at x, pointing to `side`, with a gap at height gap_at."""
    d, y = f"M{num(x)} {num(y0)}", gap_at - pitch * math.floor((gap_at - y0) / pitch) + pitch * 0.25
    while y + pitch * 0.5 <= y1:
        d += f"V{num(y)}L{num(x + side * h)} {num(y + pitch * .14)}V{num(y + pitch * .36)}L{num(x)} {num(y + pitch * .5)}"
        y += pitch
    return d + f"V{num(y1)}"


# -- motion -----------------------------------------------------------------------------------

class Letter:
    """Collects a letter's fixed drawing and its moving parts."""

    def __init__(self, name: str, width: float, seconds: float) -> None:
        self.name, self.width, self.seconds = name, width, seconds
        self.svg, self.css, self.count = "", "", 0

    def add(self, markup: str) -> None:
        self.svg += markup

    def move(self, markup: str, pose: Callable[[float], Pose]) -> None:
        """A rigid part whose pose is a function of crank angle, sampled over one closed turn."""
        frames = [pose(k * math.tau / FRAMES) for k in range(FRAMES + 1)]
        assert all(abs(a - b) < 1e-6 for a, b in zip(frames[0], frames[-1])), f"{self.name}: motion does not close"
        self._play(markup, [css_pose(p) for p in frames], self.seconds)

    def spin(self, markup: str, at: Point, turns: int, inner: str = "") -> None:
        """A part turning steadily, a whole number of times per period."""
        self._play(markup, [css_pose((*at, a)) for a in (0, 360 * turns)], self.seconds)

    def _play(self, markup: str, frames: list[str], seconds: float) -> None:
        key = f"{self.name}{self.count}"
        self.count += 1
        last = len(frames) - 1
        stops = "".join(f"{num(100 * i / last)}%{{transform:{f}}}" for i, f in enumerate(frames))
        self.css += f"@keyframes {key}{{{stops}}}.{key}{{transform:{frames[0]};animation:{key} {num(seconds)}s linear infinite}}"
        self.svg += f'<g class="{key}">{markup}</g>'


def css_pose(p: Pose) -> str:
    out = f"translate({num(p[0])}px,{num(p[1])}px) rotate({num(p[2])}deg)"
    return out + (f" scaleX({p[3]:.3f})" if len(p) > 3 else "")


def along(a: Point, b: Point) -> Pose:
    """Pose of a link pivoted at a and pointing at b."""
    return a[0], a[1], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


# -- the letters ------------------------------------------------------------------------------

def r_rack(name: str) -> Letter:
    """R: rack and pinion. The stem's rack rocks the bowl gear, whose crank pin slides the leg's foot."""
    g = Letter(name, 92, 5)
    r, n, c = 32, 20, (56, 38)
    pitch, stroke, rod = math.tau * r / n, 9, 84.5
    slide = lambda u: stroke * math.sin(u)
    turn = lambda u: -math.degrees(slide(u) / r)
    crank = lambda u: polar(c, 23, math.radians(100) - slide(u) / r)
    foot = lambda u: (crank(u)[0] + math.sqrt(rod ** 2 - (H - 8.5 - crank(u)[1]) ** 2), H - 8.5)
    g.move(bar(rod, 16), lambda u: along(crank(u), foot(u)))
    g.move(box(-13, -7.5, 26, 16) + pin(), lambda u: (*foot(u), 0))
    g.move(shape(rack(21, 11, H - 11, pitch, 1, c[1], 5.5) + "H9V11z"), lambda u: (0, slide(u), 0))
    g.add(box(0, 0, 13, H))
    g.move(gear(r, n, 14) + spokes(14, 3) + pin() + dot(polar((0, 0), 23, math.radians(100))), lambda u: (*c, turn(u)))
    g.add(f'<g transform="translate({c[0]} {c[1]})">{ghost(ring(r - 6))}</g>')
    return g


def a_toggle(name: str) -> Letter:
    """A: toggle press. Two legs share an apex pin; rolling feet spread them and a telescoping tie joins them."""
    g = Letter(name, 104, 6)
    leg, mid, wheel, tie = 131, 52, 9.5, 0.60
    spread = lambda u: 37 + 5 * math.sin(u)
    apex = lambda u: (mid, H - wheel - math.sqrt(leg ** 2 - spread(u) ** 2))
    foot = lambda u, s: (mid + s * spread(u), H - wheel)
    at = lambda u, s: tuple(p + (q - p) * tie for p, q in zip(apex(u), foot(u, s)))
    g.move(box(-30, -4, 30, 8, 1.3), lambda u: (*at(u, 1), 0))
    g.move(box(0, -8, 27, 16), lambda u: (*at(u, -1), 0))
    for s in (-1, 1):
        g.move(bar(leg, 18), lambda u, s=s: along(apex(u), foot(u, s)))
        g.move(shape(ring(6.5), 1.3) + spokes(6.5, 4, 1), lambda u, s=s: (*foot(u, s), math.degrees(s * (spread(u) - 37) / wheel)))
    g.move(dot(), lambda u: (*apex(u), 0))
    return g


def h_lift(name: str) -> Letter:
    """H: rack lift. Two pinions climb the posts' racks and carry the crossbar with them."""
    g = Letter(name, 94, 7)
    w, r, n = g.width, 9, 10
    pitch, y0 = math.tau * r / n, 75
    y = lambda u: y0 + 17 * math.sin(u)
    post = shape(f"{rack(21, 0, H, pitch, 1, y0, 4)}H0V0z")
    g.add(post + f'<g transform="translate({w} 0)scale(-1 1)">{post}</g>')
    g.move(box(30, -11, w - 60, 22), lambda u: (0, y(u), 0))
    for x, s in ((23 + r, 1), (w - 23 - r, -1)):
        g.move(gear(r, n, 0, 0, 1.2) + (dot((0, 0), 2.6) if s > 0 else pin((0, 0), 2.6)), lambda u, x=x, s=s: (x, y(u), math.degrees(s * (y(u) - y0) / r)))
    return g


def u_chain(name: str) -> Letter:
    """U: roller chain. It runs down one side, round an 18-tooth sprocket and up the other."""
    g = Letter(name, 92, 9)
    n, r, c = 18, 35, (46, 104)
    pitch = math.tau * r / n
    path = lambda y: f"M{c[0] - r} {num(y)}V{c[1]}A{r} {r} 0 0 0 {c[0] + r} {c[1]}V{num(y)}"
    # rollers sit a whole number of pitches from the top of the chain, so put a tooth gap under each;
    # the channel hides the engaged half of the sprocket
    g.spin(line(teeth(r, n, math.pi + (c[1] - 5) / r + math.pi / n) + ring(27), 1, T.N500) + spokes(27, 6, 1, T.N500) + pin(), c, -1)
    g.add(line(path(0), 23.7) + line(path(1.7), 20.3, T.PAPER) + line(path(5), 0.9, ACCENT))
    # the chain is dashes on the letter's own centre line: one pitch per tooth of the sprocket
    g.css += f"@keyframes {name}c{{to{{stroke-dashoffset:{num(-pitch)}}}}}.{name}c{{animation:{name}c {num(g.seconds / n)}s linear infinite}}"
    dash = f' class="{name}c" stroke-linecap="round" stroke-dasharray="0 {num(pitch)}"'
    g.add(line(path(5), 7, INK, dash) + line(path(5), 4.6, T.PAPER, dash))
    return g


def l_twin(name: str) -> Letter:
    """L: ninety-degree twin, the engine named after the letter. Both pistons share one crank pin."""
    g = Letter(name, 82, 3)
    c, e = (13, 137), 7
    g.add(shape(f"M0 0H26V{H - 26}H{g.width}V{H}H0z") + line(f"M7 110V10H19V110M34 {H - 19}H{g.width - 8}V{H - 7}H34", 1.1))
    crank = lambda u: polar(c, e, u)
    up = lambda u: (c[0], crank(u)[1] - math.sqrt(66 ** 2 - (crank(u)[0] - c[0]) ** 2))
    out = lambda u: (crank(u)[0] + math.sqrt(36 ** 2 - (crank(u)[1] - c[1]) ** 2), c[1])
    g.move(box(-6, -20, 12, 26, 1.3) + line("M-6-15h12M-6-11h12", 1), lambda u: (*up(u), 0))
    g.move(box(-5, -6, 17, 12, 1.3) + line("M8-6v12M5-6v12", 1), lambda u: (*out(u), 0))
    g.spin(line(ring(10), 1.2) + ghost(ring(e)), c, 1)
    g.move(line("M0 0H66", 2), lambda u: along(crank(u), up(u)))
    g.move(line("M0 0H36", 2), lambda u: along(crank(u), out(u)))
    g.move(pin((0, 0), 2.4), lambda u: (*up(u), 0))
    g.move(pin((0, 0), 2.4), lambda u: (*out(u), 0))
    g.move(dot((0, 0), 3), lambda u: (*crank(u), 0))
    return g


def m_linkage(name: str) -> Letter:
    """M: five-bar linkage. The posts rock on their feet, mirrored, and the joined links dip between them."""
    g = Letter(name, 118, 5)
    post, base, half = 130, 10, g.width / 2
    lean = lambda u: math.radians(3.2) * math.sin(u)
    top = lambda u, s: (half + s * (half - 11 - post * math.sin(lean(u))), H - base - post * math.cos(lean(u)))
    link = math.hypot(half - 11, 80)
    dip = lambda u: meet(top(u, -1), link, top(u, 1), link, 1)
    for s in (-1, 1):
        g.move(bar(link, 16), lambda u, s=s: along(top(u, s), dip(u)))
    for s in (-1, 1):
        foot = (half + s * (half - 11), H - base)
        g.move(bar(post, 19) + ghost(f"M8 0H{post - 8}") + pin() + pin((post, 0)), lambda u, s=s, foot=foot: along(foot, top(u, s)))
    g.move(dot(), lambda u: (*dip(u), 0))
    return g


def i_screw(name: str) -> Letter:
    """I: lead screw. Ten turns run the nut down, ten bring it back; the thread keeps step with it."""
    g = Letter(name, 32, 10)
    pitch, travel = 8.4, 84
    y = lambda u: 33 + travel * (1 - math.cos(u)) / 2
    g.add(f'<clipPath id="{name}s"><path d="M6 0h20v{H}h-20z"/></clipPath>' + box(6, 0, 20, H))
    g.add(f'<g clip-path="url(#{name}s)">')
    g.move(line("".join(f"M4 {num(k * pitch)}l24-6" for k in range(-11, 20)), 1.1), lambda u: (0, y(u) - 33, 0))
    g.add("</g>" + box(0, 0, 32, 13) + box(0, H - 13, 32, 13))
    g.move(shape("M0-10h32v20h-32z") + line("M8-10v20M24-10v20", 1) + dot((16, 0), 3), lambda u: (0, y(u), 0))
    return g


def t_beam(name: str) -> Letter:
    """T: walking-beam engine. A crank rocks the beam, whose far end works a piston."""
    g = Letter(name, 100, 4)
    mid, arm, pivot, hub, e = 50, 39, (50, 13), (89, 133), 6
    rod = math.hypot(hub[0] - pivot[0] - arm, hub[1] - pivot[1])
    crank = lambda u: polar(hub, e, u)
    end = lambda u: meet(pivot, arm, crank(u), rod, -1)
    tilt = lambda u: math.atan2(end(u)[1] - pivot[1], end(u)[0] - pivot[0])
    far = lambda u: polar(pivot, arm, tilt(u) + math.pi)
    head = lambda u: (11, far(u)[1] + math.sqrt(92 ** 2 - (far(u)[0] - 11) ** 2))
    g.add(line(f"M4 95V{H}H18V95", 1, T.N500))
    g.move(line("M0 0H92", 1.3, ACCENT), lambda u: along(far(u), head(u)))
    g.move(box(-6, 0, 12, 10, 1), lambda u: (*head(u), 0))
    g.spin(line(ring(11), 1, T.N500) + spokes(11, 4, 0.9, FAINT), hub, 1)
    g.move(line(f"M0 0H{num(rod)}", 1.3, ACCENT), lambda u: along(crank(u), end(u)))
    g.move(dot((0, 0), 2.6), lambda u: (*crank(u), 0))
    g.add(box(mid - 11, 14, 22, H - 14))
    g.move(shape("M-50-9L0-13L50-9V9L0 13L-50 9z") + pin((-arm, 0)) + pin((arm, 0)) + pin((0, 0), 5), lambda u: (*pivot, math.degrees(tilt(u))))
    return g


def r_planetary(name: str) -> Letter:
    """R: planetary gearbox in the bowl, ring gear held, with a sprung strut for the leg."""
    g = Letter(name, 92, 12)
    c, ring_n, sun_n, planet_n = (55, 38), 24, 12, 6
    assert ring_n == sun_n + 2 * planet_n and (ring_n + sun_n) % 3 == 0, "three planets would not assemble"
    m = 25 / ring_n  # half module: pitch radius per tooth
    foot = lambda u: (78 + 4 * math.sin(3 * u), H - 7)
    eye = (37, 72)
    reach = lambda u: math.dist(eye, foot(u))
    back = lambda u: along(foot(u), eye)
    g.move(line("M0-3H46V3H0", 1.1), back)
    g.move(line("M0 0" + "".join(f"L{num(2 + 3.6 * k)} {-8 if k % 2 else 8}" for k in range(11)) + "L40 0", 1.5), lambda u: (*back(u), (reach(u) - 40) / 40))
    g.move(bar(42, 18), lambda u: along(eye, foot(u)))
    g.move(shape(ring(7), 1.4) + spokes(7, 4, 1), lambda u: (*foot(u), math.degrees((foot(u)[0] - 78) / 7)))
    g.add(box(0, 0, 22, H))
    g.add(f'<g transform="translate({c[0]} {c[1]})">{shape(ring(37) + teeth(25, ring_n, math.pi / ring_n, True))}{ghost(ring(31.5))}</g>')
    # held ring: one carrier turn is 1 + ring/sun sun turns and -ring/planet planet turns on the carrier
    carrier = Letter(name + "p", 0, g.seconds)
    for k in range(3):
        carrier.add(f'<g transform="rotate({120 * k})">')
        carrier.spin(gear(planet_n * m, planet_n, 0, 0, 1.1) + (dot((0, 0), 2) if k == 0 else pin((0, 0), 1.9)), ((sun_n + planet_n) * m, 0), -ring_n // planet_n)
        carrier.add("</g>")
    g.css += carrier.css
    g.spin(gear(sun_n * m, sun_n, 0, math.pi / sun_n, 1.2) + spokes(8, 3, 1) + pin((0, 0), 2.6), c, 1 + ring_n // sun_n)
    g.spin(carrier.svg, c, 1)
    return g


def a_pendulum(name: str) -> Letter:
    """A: clock pendulum. The bob swings from the apex, behind the tie bar and between the legs."""
    g = Letter(name, 104, 3)
    mid, spread, top = 52, 37, 9
    g.move(line("M0 0H114", 1.3, ACCENT) + f'<g transform="translate(123 0)">{shape(ring(8), 1.4, ACCENT)}{dot((0, 0), 2)}</g>', lambda u: (mid, top, 90 + 9 * math.sin(u)))
    g.add(box(mid - 26, 84, 52, 17))
    length = math.hypot(spread, H - 10 - top)
    for s in (-1, 1):
        x, y, a = along((mid, top), (mid + s * spread, H - 10))
        g.add(f'<g transform="translate({x} {y})rotate({num(a)})">{bar(length, 18)}</g>')
        g.add(box(mid + s * spread - 12, H - 7, 24, 7))
    g.add(pin((mid, top), 4.5))
    return g


NAME = (r_rack, a_toggle, h_lift, u_chain, l_twin, None, m_linkage, i_screw, t_beam, r_planetary, a_pendulum)


def hung_name(x0: float, x1: float, y0: float, sag: float, space: float = 34, drop: float = 20) -> tuple[str, str]:
    """(markup, css) of the name strung between x0 and x1 on a cable that starts and ends at height y0."""
    letters = [make(chr(97 + i)) if make else None for i, make in enumerate(NAME)]
    inset = 14
    gap = (x1 - x0 - 2 * inset - space - sum(g.width for g in letters if g)) / (len(letters) - 3)
    cable = lambda t: (x0 + (x1 - x0) * t, y0 + 4 * sag * t * (1 - t))
    ends = "".join(f"M{num(x)} {num(y0 - 9)}v18M{num(x - 9)} {num(y0)}h18" for x in (x0, x1))
    svg = line(f"M{num(x0)} {num(y0)}Q{num((x0 + x1) / 2)} {num(y0 + 2 * sag)} {num(x1)} {num(y0)}", 1.5, T.A700) + line(ends, 1, T.N500)
    css = ".swing{animation:swing 5.2s ease-in-out infinite alternate}@keyframes swing{from{transform:rotate(-.9deg)}to{transform:rotate(.9deg)}}"

    trolley = Letter("w", 0, 30)
    trolley.move(f'<path d="M-8-9h16v7h-16z" fill="{T.A700}"/>', lambda u: (*cable(0.5 - 0.48 * math.cos(u)), 0))
    svg, css = svg + trolley.svg, css + trolley.css

    x = x0 + inset
    for i, g in enumerate(letters):
        if g is None:
            x += space - gap
            continue
        half = g.width / 2
        hx, hy = cable((x + half - x0) / (x1 - x0))
        reach = min(half - 4, 22)
        svg += (
            f'<g transform="translate({num(hx)} {num(hy)})"><g class="swing" style="animation-delay:{num(-i * 1.7)}s">'
            + line(f"M{num(-reach)} {num(drop)}L0 4L{num(reach)} {num(drop)}M{num(-half)} {num(drop)}H{num(half)}", 1, T.N500)
            + f'<circle r="4.5" fill="{T.PAPER}" stroke="{T.A700}" stroke-width="1.5"/><circle r="1.5" fill="{T.A700}"/>'
            + f'<g transform="translate({num(-half)} {num(drop + 2)})">{line(f"M-3 {H + .8}H{num(g.width + 3)}", 1, FAINT)}{g.svg}</g></g></g>\n'
        )
        css += g.css
        x += g.width + gap
    return svg, css
