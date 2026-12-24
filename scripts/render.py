#!/usr/bin/env python3
"""Render the neofetch-style profile card (dark + light SVG).

- Left : ASCII RoboMaster energy rune (能量机关). Its five arms light up one by one
         in a random order, like a real activation, then flash and reset (SMIL).
- Right: neofetch-style info, dotted leaders, live GitHub stats.

Pure stdlib. Usage:  python scripts/render.py      (GITHUB_TOKEN optional)
"""
import datetime as dt
import json
import math
import os
import time
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
USER = "oife"
HOST = "qianli-vision"

# ───────────────────────── editable profile data ─────────────────────────
INFO = [
    ("OS", "Windows 11, Ubuntu 22.04 LTS"),
    ("Uptime", "{uptime}"),
    ("Host", "RoboMaster Vision Group"),
    ("Kernel", "C++17 / CUDA"),
    None,
    ("Languages.Programming", "C++, C, Python, C#"),
    ("Languages.Real", "Chinese, English"),
    None,
    ("Stack.Vision", "OpenCV, Eigen, YOLO"),
    ("Stack.Deploy", "ONNX, CUDA, TensorRT 10"),
    ("Stack.Robotics", "ROS2, Serial/CAN, Unity Sim"),
    None,
    ("Focus.AutoAim", "PnP -> EKF -> Ballistics"),
    ("Focus.Rune", "RANSAC sine fit, Big/Small Buff"),
]
ROADMAP = [  # TensorRT 最小推理闭环，学完一项把 ROADMAP_DONE +1
    "ONNX layout",
    "CUDA stream",
    "preprocess kernel",
    "TRT10 runtime",
    "enqueueV3 e2e",
]
ROADMAP_DONE = 0
CONTACT = [("Email", "1814640173@qq.com")]

# ───────────────────────── theme ─────────────────────────
THEMES = {
    "dark": dict(bg="#161b22", border="#30363d", key="#ffa657", val="#a5d6ff",
                 dot="#484f58", text="#c9d1d9", add="#3fb950", rm="#f85149",
                 arm_off="#30363d", arm_on="#58a6ff", hub="#ffa657"),
    "light": dict(bg="#f6f8fa", border="#d0d7de", key="#953800", val="#0a3069",
                  dot="#afb8c1", text="#24292f", add="#1a7f37", rm="#cf222e",
                  arm_off="#ccd3da", arm_on="#0969da", hub="#953800"),
}

# ───────────────────────── layout ─────────────────────────
W, H = 985, 530
ART_X, ART_Y = 22, 36          # ascii art origin
ART_FS, ART_LH = 10, 10.6      # ascii font size / line height
ART_COLS, ART_ROWS = 72, 44
TXT_X, TXT_Y = 468, 44         # info column origin
TXT_FS, TXT_LH = 14, 17.4
COLS = 57                      # info column width in chars
FONT = "'JetBrains Mono','Cascadia Code','SF Mono',Consolas,'Liberation Mono',Menlo,monospace"


# ───────────────────────── GitHub stats ─────────────────────────
def gh(path):
    req = urllib.request.Request("https://api.github.com" + path,
                                 headers={"Accept": "application/vnd.github+json",
                                          "User-Agent": "profile-render"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        req.add_header("Authorization", "Bearer " + tok)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, (json.loads(r.read() or b"null"))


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
        if not isinstance(data, list):
            data = None
        for c in data or []:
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
        cache.write_text(json.dumps(s, indent=2), encoding="utf-8")
        return s
    except Exception as e:  # network / rate limit -> fall back to last good stats
        print("stats fetch failed, using cache:", e)
        if cache.exists():
            return json.loads(cache.read_text(encoding="utf-8"))
        return dict(repos=0, stars=0, followers=0, commits=0, add=0, rm=0,
                    created="2022-07-10T00:00:00Z")


def uptime(created):
    a = dt.date.fromisoformat(created[:10])
    b = dt.date.today()
    months = (b.year - a.year) * 12 + b.month - a.month - (b.day < a.day)
    anchor_m = a.month - 1 + months
    anchor = dt.date(a.year + anchor_m // 12, anchor_m % 12 + 1, min(a.day, 28))
    days = (b - anchor).days
    return "%d years, %d months, %d days" % (months // 12, months % 12, days)


# ───────────────────────── ASCII energy rune ─────────────────────────
RAMP = " .:-=+*#%@"
CW_ASSUMED = 6.0  # px per char at ART_FS (aspect correction)
ARMS = [math.radians(90 + 72 * k) for k in range(5)]


def shape(x, y):
    """Intensity in [0,1] for point (px, y-up) relative to rune centre."""
    r = math.hypot(x, y)
    if r < 13:
        return 1.0
    if 22 < r < 27:
        return 0.85
    best = 0.0
    for a in ARMS:
        u = x * math.cos(a) + y * math.sin(a)
        v = -x * math.sin(a) + y * math.cos(a)
        if 33 < u < 95 and abs(v) < 3.5 + (u - 33) * 0.07:            # tapered arm
            best = max(best, 0.5 if abs(v) < 1.6 + (u - 33) * 0.03 else 0.32)
        d = math.hypot(u - 152, v)                                    # target
        if 52 < d < 59:
            best = max(best, 1.0)
        elif 30 < d < 35:
            best = max(best, 0.55)
        elif d < 12:
            best = max(best, 0.95)
    return best


def rune_grid():
    """Return {group: [row strings]}; groups 0..4 = arms, 'hub' = centre."""
    cx, cy = ART_COLS * CW_ASSUMED / 2, ART_ROWS * ART_LH / 2
    groups = {g: [[" "] * ART_COLS for _ in range(ART_ROWS)] for g in ["hub", 0, 1, 2, 3, 4]}
    n = 4
    for row in range(ART_ROWS):
        for col in range(ART_COLS):
            acc = 0.0
            for i in range(n):
                for j in range(n):
                    x = (col + (i + .5) / n) * CW_ASSUMED - cx
                    y = cy - (row + (j + .5) / n) * ART_LH
                    acc += shape(x, y)
            cov = acc / (n * n)
            if cov < 0.04:
                continue
            ch = RAMP[min(len(RAMP) - 1, max(1, int(round(cov * (len(RAMP) - 1)))))]
            x = (col + .5) * CW_ASSUMED - cx
            y = cy - (row + .5) * ART_LH
            if math.hypot(x, y) < 31:
                g = "hub"
            else:
                ang = math.atan2(y, x)
                g = min(range(5), key=lambda k: abs(math.remainder(ang - ARMS[k], math.tau)))
            groups[g][row][col] = ch
    # stamp the "R" logo in the hub
    mr, mc = ART_ROWS // 2, ART_COLS // 2
    for dc, ch in zip((-1, 0, 1), " R "):
        groups["hub"][mr][mc + dc] = ch
    return {g: ["".join(r) for r in rows] for g, rows in groups.items()}


# ───────────────────────── text helpers ─────────────────────────
def kv(key, val, width=COLS):
    n = max(2, width - len(key) - len(val) - 3)
    return [(key, "k"), (":", "t"), (" " + "." * n + " ", "d"), (val, "v")]


def section(title):
    return [("- " + title + " ", "k"), ("\u2500" * (COLS - len(title) - 3), "d")]


def fmt(n):
    return "{:,}".format(n)


def info_lines(s):
    up = uptime(s["created"])
    L = [[("%s@%s" % (USER, HOST), "k"), (" " + "\u2500" * (COLS - len(USER) - len(HOST) - 2), "d")]]
    for item in INFO:
        L.append([] if item is None else kv(item[0], item[1].format(uptime=up)))
    L.append([])
    L.append(section("Roadmap: TensorRT"))
    bar = "\u2588" * ROADMAP_DONE + "\u2591" * (len(ROADMAP) - ROADMAP_DONE)
    nxt = ROADMAP[ROADMAP_DONE] if ROADMAP_DONE < len(ROADMAP) else "done!"
    prog = "%d/%d" % (ROADMAP_DONE, len(ROADMAP))
    L.append(kv("Next", nxt, COLS - len(bar) - len(prog) - 2) + [(" " + prog + " ", "t"), (bar, "v")])
    L.append([])
    L.append(section("Contact"))
    for k, v in CONTACT:
        L.append(kv(k, v))
    L.append([])
    L.append(section("GitHub Stats"))
    half = (COLS - 3) // 2
    L.append(kv("Repos", fmt(s["repos"]), half) + [(" | ", "d")] + kv("Stars", fmt(s["stars"]), COLS - half - 3))
    L.append(kv("Commits", fmt(s["commits"]), half) + [(" | ", "d")] + kv("Followers", fmt(s["followers"]), COLS - half - 3))
    tail = [(" ( ", "t"), (fmt(s["add"]) + "++", "a"), (", ", "t"), (fmt(s["rm"]) + "--", "r"), (" )", "t")]
    tail_len = sum(len(t) for t, _ in tail)
    L.append(kv("Lines of Code", fmt(s["add"] - s["rm"]), COLS - tail_len) + tail)
    return L


# ───────────────────────── SVG ─────────────────────────
def render(theme, s, grid, order):
    c = THEMES[theme]
    out = []
    o = out.append
    o('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
      'font-family="%s" role="img" aria-label="%s@%s neofetch">' % (W, H, W, H, FONT, USER, HOST))
    o("<style>"
      ".k{fill:%(key)s}.v{fill:%(val)s}.d{fill:%(dot)s}.t{fill:%(text)s}"
      ".a{fill:%(add)s}.r{fill:%(rm)s}"
      "text{white-space:pre}" % c + "</style>")
    o('<rect x=".5" y=".5" width="%d" height="%d" rx="12" fill="%s" stroke="%s"/>'
      % (W - 1, H - 1, c["bg"], c["border"]))

    # ascii rune: 8s activation cycle
    T = 8.0
    o('<g font-size="%d" xml:space="preserve">' % ART_FS)
    for g in ["hub", 0, 1, 2, 3, 4]:
        rows = grid[g]
        if g == "hub":
            o('<text fill="%s">' % c["hub"])
        else:
            ti = 0.9 + order.index(g) * 0.9          # arm lights at ti seconds
            vals = ";".join([c["arm_off"], c["arm_on"], c["arm_off"], c["arm_on"], c["arm_off"], c["arm_on"], c["arm_off"]])
            kt = "0;%.4f;%.4f;%.4f;%.4f;%.4f;%.4f" % (ti / T, 5.6 / T, 5.8 / T, 6.0 / T, 6.2 / T, 6.6 / T)
            o('<text fill="%s"><animate attributeName="fill" calcMode="discrete" dur="%ss" '
              'repeatCount="indefinite" keyTimes="%s" values="%s"/>' % (c["arm_off"], T, kt, vals))
        for i, row in enumerate(rows):
            if row.strip():
                o('<tspan x="%d" y="%.1f">%s</tspan>' % (ART_X, ART_Y + i * ART_LH, escape(row)))
        o("</text>")
    o("</g>")

    # info column, staggered fade-in
    o('<g font-size="%d" xml:space="preserve">' % TXT_FS)
    lines = info_lines(s)
    lines.append([])
    lines.append([("%s@%s" % (USER, HOST), "k"), (":", "t"), ("~", "v"), ("$ ", "t"), ("\u2588", "cursor")])
    for i, segs in enumerate(lines):
        if not segs:
            continue
        y = TXT_Y + i * TXT_LH
        body = "".join(
            ('<tspan fill="%s">\u2588<animate attributeName="fill" calcMode="discrete" '
             'values="%s;transparent" dur="1.1s" repeatCount="indefinite"/></tspan>' % (c["val"], c["val"]))
            if cl == "cursor" else '<tspan class="%s">%s</tspan>' % (cl, escape(tx))
            for tx, cl in segs)
        o('<text x="%d" y="%.1f" opacity="0">%s<animate attributeName="opacity" from="0" to="1" '
          'begin="%.2fs" dur="0.3s" fill="freeze"/></text>' % (TXT_X, y, body, 0.15 + i * 0.045))
    o("</g></svg>")
    return "\n".join(out)


def main():
    ASSETS.mkdir(exist_ok=True)
    s = load_stats()
    grid = rune_grid()
    order = [0, 3, 1, 4, 2]  # activation order, like a real (random) rune
    for theme in THEMES:
        (ASSETS / ("neofetch-%s.svg" % theme)).write_text(render(theme, s, grid, order), encoding="utf-8")
    print("rendered", s)


if __name__ == "__main__":
    main()
