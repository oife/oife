"""Shared design tokens + helpers for the HUD-style profile SVGs."""
import base64
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"

# ── palette: a RoboMaster camera feed. our system = blue, enemy armor = red ──
C = dict(
    void="#07101a",      # camera black, slightly blue
    void2="#0a1724",
    grid="#1a3a57",
    line="#1b2d40",      # frames, hairlines
    dim="#5f7c98",       # secondary text
    ink="#e4edf5",       # primary text
    ally="#3ab4ff",      # our reticle / prediction / pipeline
    enemy="#ff3d57",     # enemy armor light bars, lock box
    hit="#fff4f5",
    plate="#111b27",
)

DISPLAY = "'Barlow Condensed','Arial Narrow',sans-serif"
MONO = "'JetBrains Mono','Cascadia Code',Consolas,monospace"
CJK = "'PingFang SC','Microsoft YaHei','Noto Sans CJK SC',sans-serif"


def font_css():
    out = []
    for fam, file, w in [("Barlow Condensed", "BarlowCondensed-500.woff2", 500),
                         ("Barlow Condensed", "BarlowCondensed-700.woff2", 700),
                         ("JetBrains Mono", "JetBrainsMono-400.woff2", 400)]:
        b64 = base64.b64encode((FONTS / file).read_bytes()).decode()
        out.append("@font-face{font-family:'%s';font-weight:%d;"
                   "src:url(data:font/woff2;base64,%s) format('woff2')}" % (fam, w, b64))
    return "".join(out)


def bezier_ease(x1, y1, x2, y2):
    """CSS/SMIL cubic-bezier easing as a python function u->v."""
    def bx(t):
        return 3 * (1 - t) ** 2 * t * x1 + 3 * (1 - t) * t ** 2 * x2 + t ** 3

    def by(t):
        return 3 * (1 - t) ** 2 * t * y1 + 3 * (1 - t) * t ** 2 * y2 + t ** 3

    def f(u):
        lo, hi = 0.0, 1.0
        for _ in range(40):
            mid = (lo + hi) / 2
            if bx(mid) < u:
                lo = mid
            else:
                hi = mid
        return by((lo + hi) / 2)
    return f


def windows(values_on, values_off, spans, T):
    """Discrete SMIL keyTimes/values: `on` inside each (t0,t1) span, `off` elsewhere."""
    kt, vals = [0.0], [values_off]
    for t0, t1 in sorted(spans):
        if t0 <= 0:
            vals[0] = values_on
        else:
            kt.append(t0 / T); vals.append(values_on)
        if t1 < T:
            kt.append(t1 / T); vals.append(values_off)
    return ";".join("%.4f" % k for k in kt), ";".join(vals)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def corner_brackets(x0, y0, x1, y1, L, stroke, width=2, extra=""):
    p = []
    for (cx, cy, dx, dy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        p.append("M%.1f %.1fv%.1fM%.1f %.1fh%.1f" % (cx, cy + dy * L, -dy * L, cx, cy, dx * L))
    return '<path d="%s" fill="none" stroke="%s" stroke-width="%s" %s/>' % ("".join(p), stroke, width, extra)
