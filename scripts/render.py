#!/usr/bin/env python3
"""Status card: vector energy rune (big-rune speed law) + live GitHub telemetry.

Runs daily in GitHub Actions. Pure stdlib; GITHUB_TOKEN optional.
    python scripts/render.py
"""
import datetime as dt
import json
import math
import os
import time
import urllib.request

from hudkit import C, DISPLAY, MONO, ROOT, font_css, windows, esc

ASSETS = ROOT / "assets"
USER = "oife"

# ───────────── editable profile data ─────────────
STACK = [("vision", "OpenCV, Eigen, YOLO"),
         ("deploy", "ONNX, CUDA, TensorRT 10"),
         ("robotics", "ROS2, serial/CAN, Unity sim"),
         ("lang", "C++17, C, Python, C#")]
FOCUS = [("auto-aim", "PnP, EKF, ballistics"),
         ("rune", "RANSAC sine fit, big/small buff")]
ROADMAP = ["ONNX layout", "CUDA stream", "preprocess kernel", "TRT10 runtime", "enqueueV3 e2e"]
ROADMAP_DONE = 0          # 学完一项 +1

W, H = 1200, 430


# ───────────── GitHub stats ─────────────
def gh(path):
    req = urllib.request.Request("https://api.github.com" + path,
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-render"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        req.add_header("Authorization", "Bearer " + tok)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, json.loads(r.read() or b"null")


def fetch_stats():
    _, user = gh("/users/" + USER)
    _, repos = gh("/users/%s/repos?per_page=100&type=owner" % USER)
    stars = sum(r["stargazers_count"] for r in repos if not r["fork"])
    commits = add = rm = 0
    for r in repos:
        data = None
        for _ in range(6):  # stats endpoint answers 202 while computing
            try:
                code, data = gh("/repos/%s/%s/stats/contributors" % (USER, r["name"]))
            except Exception as e:
                print("skip", r["name"], e)
                code, data = 0, None
                break
            if code == 200:
                break
            time.sleep(3)
        for c in data if isinstance(data, list) else []:
            if (c.get("author") or {}).get("login", "").lower() == USER.lower():
                commits += c["total"]
                add += sum(w["a"] for w in c["weeks"])
                rm += sum(w["d"] for w in c["weeks"])
    return dict(repos=user["public_repos"], stars=stars, followers=user["followers"],
                commits=commits, add=add, rm=rm, created=user["created_at"])


def load_stats():
    cache = ASSETS / "stats.json"
    try:
        s = fetch_stats()
        if s["commits"] == 0 and cache.exists():       # stats API hiccup: keep last good numbers
            old = json.loads(cache.read_text(encoding="utf-8"))
            s.update({k: old[k] for k in ("commits", "add", "rm")})
        cache.write_text(json.dumps(s, indent=2), encoding="utf-8")
        return s
    except Exception as e:
        print("stats fetch failed, using cache:", e)
        return json.loads(cache.read_text(encoding="utf-8"))


def compact(n):
    return "%.1fk" % (n / 1000) if n >= 10000 else "{:,}".format(n)


def years_since(created):
    d = (dt.date.today() - dt.date.fromisoformat(created[:10])).days
    return "%.1f" % (d / 365.25)


# ───────────── energy rune ─────────────
ORDER = [0, 3, 1, 4, 2]       # activation order (random on a real rune)
RT = 8.0                      # activation cycle


def rune_rotation_values():
    """Big rune: w(t) = 0.785 sin(1.884 t) + 1.305 rad/s, slowed 2.5x, looped seamlessly."""
    slow, periods = 2.5, 13                       # 13 speed periods ~= 9 full turns
    P = 2 * math.pi / 1.884
    D = P * periods
    theta = lambda t: 1.305 * t - 0.785 / 1.884 * math.cos(1.884 * t)
    total = theta(D) - theta(0)
    turns = round(total / (2 * math.pi))
    k = turns * 2 * math.pi / total               # tiny correction so the loop closes exactly
    n = periods * 16
    vals = ["%.2f" % math.degrees(k * (theta(D * i / n) - theta(0))) for i in range(n + 1)]
    return ";".join(vals), D * slow


def rune_svg(cx, cy):
    o = []
    a = o.append
    vals, dur = rune_rotation_values()
    a('<g transform="translate(%d %d)">' % (cx, cy))
    a('<circle r="186" fill="none" stroke="%s" stroke-dasharray="2 10"/>' % C["line"])
    a('<g><animateTransform attributeName="transform" type="rotate" dur="%.2fs" repeatCount="indefinite" values="%s"/>'
      % (dur, vals))
    off, on = "#21405d", C["ally"]
    for k in range(5):
        ti = 0.8 + ORDER.index(k) * 0.9
        spans = [(ti, 5.6), (5.8, 6.0), (6.2, 6.6)]
        kt, v = windows(on, off, spans, RT)
        anim = ('<animate attributeName="%%s" calcMode="discrete" dur="%ss" repeatCount="indefinite" keyTimes="%s" values="%s"/>'
                % (RT, kt, v))
        kt2, v2 = windows("1", "0", spans, RT)
        a('<g transform="rotate(%d)" stroke="%s" fill="none">%s' % (k * 72, off, anim % "stroke"))
        # arm frame
        a('<path d="M-7 -36L-13 -104M7 -36L13 -104M-13 -104H13M-7 -36H7" stroke-width="1.6"/>')
        # flowing chevrons (only while lit)
        a('<g opacity="0" stroke-width="2"><animate attributeName="opacity" calcMode="discrete" dur="%ss" '
          'repeatCount="indefinite" keyTimes="%s" values="%s"/>' % (RT, kt2, v2))
        for j in range(3):
            y = -48 - j * 18
            a('<path d="M-6 %d L0 %d L6 %d"><animate attributeName="opacity" values=".2;1;.2" dur=".9s" begin="%.2fs" '
              'repeatCount="indefinite"/></path>' % (y + 4, y - 2, y + 4, -j * .3))
        a("</g>")
        # target rings
        a('<circle cy="-140" r="34" stroke-width="3"/><circle cy="-140" r="23" stroke-width="1.2"/>'
          '<circle cy="-140" r="12" stroke-width="1.2"/>')
        a('<circle cy="-140" r="4.5" stroke="none" fill="%s">%s</circle>' % (off, anim % "fill"))
        a("</g>")
    a("</g>")
    # hub (outside the rotation so the R stays upright)
    a('<circle r="26" fill="%s" stroke="%s" stroke-width="1.6"/>' % (C["void"], C["enemy"]))
    a('<text y="9" text-anchor="middle" class="d" font-weight="700" font-size="26" fill="%s">R</text>' % C["enemy"])
    a("</g>")
    a('<text x="%d" y="%d" text-anchor="middle" class="m" font-size="11" fill="%s">big rune   w(t) = 0.785 sin(1.884t) + 1.305</text>'
      % (cx, cy + 204, C["dim"]))
    return "".join(o)


# ───────────── card ─────────────
def render(s):
    o = []
    a = o.append
    a('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" '
      'aria-label="Status: stack, focus, GitHub stats and TensorRT roadmap">' % (W, H, W, H))
    a("<style>%s.d{font-family:%s}.m{font-family:%s}</style>" % (font_css(), DISPLAY, MONO))
    a('<defs><clipPath id="s-frame"><rect width="%d" height="%d" rx="16"/></clipPath>'
      '<radialGradient id="s-bg" cx=".18" cy=".5" r=".9"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></radialGradient>'
      '<filter id="s-glow" x="-30%%" y="-30%%" width="160%%" height="160%%"><feGaussianBlur stdDeviation="2.2" result="b"/>'
      '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
      '<pattern id="s-scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" opacity=".025"/></pattern>'
      '</defs>' % (W, H, "#0c1c2c", C["void"]))
    a('<g clip-path="url(#s-frame)"><rect width="%d" height="%d" fill="url(#s-bg)"/>' % (W, H))

    a('<g filter="url(#s-glow)">%s</g>' % rune_svg(230, 200))
    a('<line x1="460" y1="44" x2="460" y2="%d" stroke="%s"/>' % (H - 44, C["line"]))

    def heading(x, y, text):
        a('<text x="%d" y="%d" class="d" font-weight="500" font-size="22" fill="%s">%s</text>' % (x, y, C["ink"], esc(text)))

    def rows(x, y, items, keyw=92):
        for i, (k, v) in enumerate(items):
            yy = y + i * 24
            a('<text x="%d" y="%d" class="m" font-size="13" fill="%s">%s</text>' % (x, yy, C["dim"], esc(k)))
            a('<text x="%d" y="%d" class="m" font-size="13" fill="%s">%s</text>' % (x + keyw, yy, C["ink"], esc(v)))

    L = 500
    heading(L, 76, "Stack")
    rows(L, 108, STACK)
    heading(L, 236, "Focus")
    rows(L, 268, FOCUS)

    R = 850
    heading(R, 76, "GitHub")
    cells = [(compact(s["commits"]), "commits"), (years_since(s["created"]), "years on GitHub"),
             (str(s["repos"]), "public repos"), (None, "lines  added / removed")]
    for i, (num, label) in enumerate(cells):
        x = R + (i % 2) * 140
        y = 132 + (i // 2) * 78
        if num is None:
            a('<text x="%d" y="%d" class="d" font-weight="700" font-size="36"><tspan fill="%s">+%s</tspan>'
              '<tspan fill="%s" font-size="22" dx="6">\u2212%s</tspan></text>'
              % (x, y, C["ally"], compact(s["add"]), C["enemy"], compact(s["rm"])))
        else:
            a('<text x="%d" y="%d" class="d" font-weight="700" font-size="40" fill="%s">%s</text>' % (x, y, C["ink"], num))
        a('<text x="%d" y="%d" class="m" font-size="11" fill="%s" xml:space="preserve">%s</text>' % (x, y + 20, C["dim"], label))

    heading(R, 292, "Roadmap: TensorRT 10")
    seg_w, gap = 50, 6
    for i in range(len(ROADMAP)):
        x = R + i * (seg_w + gap)
        if i < ROADMAP_DONE:
            a('<rect x="%d" y="308" width="%d" height="8" rx="2" fill="%s"/>' % (x, seg_w, C["ally"]))
        elif i == ROADMAP_DONE:
            a('<rect x="%d" y="308" width="%d" height="8" rx="2" fill="%s"><animate attributeName="opacity" '
              'values=".25;1;.25" dur="2s" repeatCount="indefinite"/></rect>' % (x, seg_w, C["ally"]))
        else:
            a('<rect x="%.1f" y="308.5" width="%d" height="7" rx="2" fill="none" stroke="%s"/>' % (x + .5, seg_w - 1, C["grid"]))
    nxt = ROADMAP[ROADMAP_DONE] if ROADMAP_DONE < len(ROADMAP) else "done"
    a('<text x="%d" y="340" class="m" font-size="12" fill="%s">%d/%d   next: <tspan fill="%s">%s</tspan></text>'
      % (R, C["dim"], ROADMAP_DONE, len(ROADMAP), C["ink"], esc(nxt)))

    a('<text x="%d" y="%d" text-anchor="end" class="m" font-size="10" fill="%s">refreshed %s by GitHub Actions</text>'
      % (W - 40, H - 28, C["dim"], dt.date.today().isoformat()))
    a('<rect width="%d" height="%d" fill="url(#s-scan)"/></g>' % (W, H))
    a('<rect x=".5" y=".5" width="%d" height="%d" rx="16" fill="none" stroke="%s"/>' % (W - 1, H - 1, C["line"]))
    a("</svg>")
    return "\n".join(o)


def main():
    ASSETS.mkdir(exist_ok=True)
    s = load_stats()
    (ASSETS / "status.svg").write_text(render(s), encoding="utf-8")
    print("rendered", s)


if __name__ == "__main__":
    main()
