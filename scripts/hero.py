#!/usr/bin/env python3
"""Hero: an auto-aim camera feed rendered as an animated SVG (pure SMIL, no JS).

One 6 s loop: an enemy robot strafes, the detector locks its armor plate,
EKF predicts where it will be after the projectile's flight time, the gimbal
reticle chases the prediction, the ballistic solver draws an arc, we fire, the
armor light bars flash on hit. The pipeline strip at the bottom lights up each
stage in sync with the shot.
"""
import math
from hudkit import C, DISPLAY, MONO, CJK, ROOT, font_css, bezier_ease, windows, esc, corner_brackets

W, H = 1200, 600
T = 6.0                       # master loop
HORIZON, VPX = 336, 840
X0, X1, TY = 770, 960, 318    # target strafes between X0..X1 at height TY
S = 1.38                      # robot scale
EASE = bezier_ease(.45, 0, .55, 1)
LEAD_EKF, LEAD_AIM = 0.45, 0.28
FLIGHT = 0.45
SHOTS = [1.15, 4.15]
MUZZLE = (640, 650)
FOCAL = 900.0


def tx(t):
    u = (t % T) / T
    return X0 + (X1 - X0) * EASE(u / .5) if u < .5 else X1 - (X1 - X0) * EASE((u - .5) / .5)


def strafe(begin=0.0):
    return ('<animateTransform attributeName="transform" type="translate" dur="%ss" begin="%.2fs" '
            'repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" '
            'keySplines=".45 0 .55 1;.45 0 .55 1" values="%d,%d;%d,%d;%d,%d"/>'
            % (T, -begin, X0, TY, X1, TY, X0, TY))


def fade_in(at, dur=.5, total=None):
    total = total or at + dur
    return ('<animate attributeName="opacity" values="0;0;1" keyTimes="0;%.3f;1" dur="%.2fs" fill="freeze"/>'
            % (at / total, total))


def build():
    o = []
    a = o.append
    a('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" '
      'aria-label="Chen Yu - RoboMaster vision. Animated auto-aim camera feed.">' % (W, H, W, H))
    a("<style>%s"
      ".d{font-family:%s}.m{font-family:%s}.cjk{font-family:%s}"
      "</style>" % (font_css(), DISPLAY, MONO, CJK))

    # ── defs ──
    a("<defs>")
    a('<clipPath id="h-frame"><rect width="%d" height="%d" rx="16"/></clipPath>' % (W, H))
    a('<linearGradient id="h-bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/>'
      '<stop offset=".56" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
      % (C["void"], C["void2"], C["void"]))
    a('<linearGradient id="h-floor" gradientUnits="userSpaceOnUse" x1="0" y1="%d" x2="0" y2="%d">'
      '<stop offset="0" stop-color="%s" stop-opacity="0"/><stop offset="1" stop-color="%s" stop-opacity=".9"/>'
      '</linearGradient>' % (HORIZON, H, C["grid"], C["grid"]))
    a('<linearGradient id="h-left" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="%s" stop-opacity=".97"/>'
      '<stop offset=".55" stop-color="%s" stop-opacity=".75"/><stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient>'
      % (C["void"], C["void"], C["void"]))
    a('<radialGradient id="h-vig" cx=".62" cy=".5" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/>'
      '<stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient>')
    a('<linearGradient id="h-sweep" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s" stop-opacity="0"/>'
      '<stop offset=".9" stop-color="%s" stop-opacity=".07"/><stop offset="1" stop-color="%s" stop-opacity=".25"/></linearGradient>'
      % (C["ally"], C["ally"], C["ally"]))
    a('<pattern id="h-scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" opacity=".028"/></pattern>')
    a('<filter id="h-glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="4" result="b"/>'
      '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    a('<filter id="h-soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.6" result="b"/>'
      '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    # name wipe
    a('<clipPath id="h-namewipe"><rect x="40" y="110" width="720" height="150">'
      '<animate attributeName="width" values="0;0;720" keyTimes="0;.2;1" dur="1.3s" calcMode="spline" '
      'keySplines="0 0 1 1;.2 .7 .2 1" fill="freeze"/></rect></clipPath>')
    a("</defs>")

    a('<g clip-path="url(#h-frame)">')
    a('<rect width="%d" height="%d" fill="url(#h-bg)"/>' % (W, H))

    # ── arena floor in perspective ──
    g = []
    for i in range(-14, 15):
        xb = VPX + i * 150
        g.append("M%d %dL%d %d" % (VPX + i * 6, HORIZON, xb, H + 40))
    for k in range(1, 11):
        y = HORIZON + (H - HORIZON + 40) * (k / 10) ** 2.1
        g.append("M0 %.1fH%d" % (y, W))
    a('<path d="%s" stroke="url(#h-floor)" stroke-width="1" fill="none"/>' % "".join(g))
    a('<line x1="0" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-opacity=".55"/>' % (HORIZON, W, HORIZON, C["grid"]))
    # distant arena wall blocks (silhouette)

    # ── enemy robot (strafing) ──
    a('<g>%s<g transform="scale(%s)">' % (strafe(), S))
    a('<ellipse cx="0" cy="112" rx="190" ry="13" fill="#000" opacity=".55"/>')
    # chassis + wheels + gimbal
    a('<path d="M-160 -18H160L176 74H-176Z" fill="#0c1621" stroke="#1f344a"/>')
    for wx in (-138, 138):
        a('<rect x="%d" y="52" width="52" height="60" rx="10" fill="#081019" stroke="#1a2c3f"/>' % (wx - 26))
        a('<path d="M%d 60v44M%d 60v44M%d 60v44" stroke="#15273a"/>' % (wx - 14, wx, wx + 14))
    a('<rect x="-46" y="-86" width="92" height="50" rx="6" fill="#0d1823" stroke="#20364c"/>')
    a('<rect x="-10" y="-36" width="20" height="20" fill="#0b141e" stroke="#1d3145"/>')
    a('<circle cx="0" cy="-61" r="11" fill="#060c13" stroke="#2a4259"/><circle cx="0" cy="-61" r="4" fill="#0f1c29"/>')
    # armor plate (yaw wobble = spinning robot)
    a('<g><animateTransform attributeName="transform" type="scale" values="1 1;.8 1;1 1" dur="1.5s" repeatCount="indefinite" '
      'calcMode="spline" keyTimes="0;.5;1" keySplines=".4 0 .6 1;.4 0 .6 1"/>')
    a('<path d="M-62 -42H62L70 42H-70Z" fill="%s" stroke="#2b3d51" stroke-width="1.5"/>' % C["plate"])
    a('<text x="0" y="20" text-anchor="middle" class="d" font-weight="700" font-size="58" fill="#c8d3de" opacity=".85">3</text>')
    hit_spans = [(s + FLIGHT, s + FLIGHT + .12) for s in SHOTS]
    kt, vals = windows(C["hit"], C["enemy"], hit_spans, T)
    for lx in (-88, 76):
        a('<rect x="%d" y="-40" width="12" height="78" rx="3" fill="%s" filter="url(#h-glow)">'
          '<animate attributeName="fill" calcMode="discrete" dur="%ss" repeatCount="indefinite" keyTimes="%s" values="%s"/></rect>'
          % (lx, C["enemy"], T, kt, vals))
        a('<rect x="%d" y="-32" width="2" height="62" rx="1" fill="#ffb3bf" opacity=".7"/>' % (lx + 5))
    a("</g>")
    # PnP axes
    a('<path d="M0 0h34" stroke="%s" stroke-width="2"/><path d="M0 0v-34" stroke="%s" stroke-width="2"/>'
      '<path d="M0 0l-20 18" stroke="%s" stroke-width="2"/><circle r="3" fill="%s"/>'
      % (C["enemy"], C["ally"], C["ink"], C["ink"]))
    # hit ring
    for s in SHOTS:
        t0 = (s + FLIGHT) / T
        a('<circle r="6" fill="none" stroke="%s" stroke-width="2" opacity="0">'
          '<animate attributeName="r" values="6;6;52;52" keyTimes="0;%.4f;%.4f;1" dur="%ss" repeatCount="indefinite"/>'
          '<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;%.4f;%.4f;%.4f;1" dur="%ss" repeatCount="indefinite"/>'
          '</circle>' % (C["hit"], t0, t0 + .06, T, t0, t0 + .005, t0 + .06, T))
    # lock box + label (locks on at load)
    a('<g><animateTransform attributeName="transform" type="scale" values="1.9;1.9;1" keyTimes="0;.4;1" dur="1.2s" fill="freeze" '
      'calcMode="spline" keySplines="0 0 1 1;.2 .8 .2 1"/>%s' % fade_in(.5, .5))
    a(corner_brackets(-104, -62, 104, 62, 18, C["enemy"], 2))
    a('<text x="-104" y="-74" class="d" font-weight="500" font-size="15" fill="%s" letter-spacing=".5">armor 3</text>' % C["enemy"])
    a('<text x="-50" y="-74" class="m" font-size="9" fill="%s">conf 0.97</text>' % C["ink"])
    a('<text x="104" y="78" text-anchor="end" class="m" font-size="8.5" fill="%s">PnP 4.83 m</text>' % C["dim"])
    a("</g>")
    a("</g></g>")

    # ── EKF prediction ghost (leads by flight time) ──
    a('<g opacity=".9">%s<g transform="scale(%s)">' % (strafe(LEAD_EKF), S))
    a('<rect x="-104" y="-62" width="208" height="124" fill="none" stroke="%s" stroke-width="1.2" stroke-dasharray="6 6">'
      '<animate attributeName="stroke-dashoffset" values="0;-24" dur="1s" repeatCount="indefinite"/></rect>' % C["ally"])
    a('<text x="-104" y="78" class="m" font-size="8.5" fill="%s">EKF t+%dms</text>' % (C["ally"], LEAD_EKF * 1000))
    a("</g></g>")

    # ── ballistic arcs + tracers ──
    for s in SHOTS:
        ex, ey = tx(s + FLIGHT), TY
        sx, sy = MUZZLE
        cx, cy = (sx + ex) / 2 - 30, ey - 70
        d = "M%d %dQ%.1f %.1f %.1f %.1f" % (sx, sy, cx, cy, ex, ey)
        kt, vals = windows("1", "0", [(s - .55, s + FLIGHT)], T)
        a('<path d="%s" fill="none" stroke="%s" stroke-width="1.2" stroke-dasharray="3 7" opacity="0">'
          '<animate attributeName="opacity" calcMode="discrete" dur="%ss" repeatCount="indefinite" keyTimes="%s" values="%s"/>'
          '<animate attributeName="stroke-dashoffset" values="0;-20" dur=".6s" repeatCount="indefinite"/></path>'
          % (d, C["ally"], T, kt, vals))
        kt2, vals2 = windows("1", "0", [(s, s + FLIGHT)], T)
        a('<g opacity="0"><animate attributeName="opacity" calcMode="discrete" dur="%ss" repeatCount="indefinite" keyTimes="%s" values="%s"/>'
          '<rect x="-11" y="-2.5" width="22" height="5" rx="2.5" fill="#dff3ff" filter="url(#h-glow)"/>'
          '<animateMotion dur="%ss" repeatCount="indefinite" rotate="auto" calcMode="linear" keyPoints="0;0;1;1" '
          'keyTimes="0;%.4f;%.4f;1" path="%s"/></g>'
          % (T, kt2, vals2, T, s / T, (s + FLIGHT) / T, d))

    # ── gimbal reticle (chases the prediction) ──
    a('<g>%s<g filter="url(#h-soft)">' % strafe(LEAD_AIM))
    a('<circle r="30" fill="none" stroke="%s" stroke-width="1.6" stroke-dasharray="38 9.1">'
      '<animateTransform attributeName="transform" type="rotate" values="0;360" dur="9s" repeatCount="indefinite"/></circle>' % C["ally"])
    a('<path d="M-48 0h14M34 0h14M0 -48v14M0 34v14" stroke="%s" stroke-width="1.6"/>' % C["ally"])
    a('<circle r="2.4" fill="%s"/>' % C["ally"])
    a("</g></g>")

    # ── left column legibility wash ──
    a('<rect width="660" height="%d" fill="url(#h-left)"/>' % H)
    a('<rect width="%d" height="%d" fill="url(#h-vig)"/>' % (W, H))

    # ── identity ──
    a('<g clip-path="url(#h-namewipe)"><text x="60" y="232" class="d" font-weight="700" font-size="118" fill="%s" '
      'letter-spacing="1">CHEN YU</text></g>' % C["ink"])
    a('<text x="64" y="278" class="d" font-weight="500" font-size="31" fill="%s">Vision for RoboMaster robots%s</text>'
      % (C["ally"], fade_in(.9, .6)))
    a('<text x="64" y="314" class="cjk" font-size="17" fill="%s" letter-spacing="1">把相机里的每一帧，变成云台上的一次命中。%s</text>'
      % (C["dim"], fade_in(1.1, .6)))

    # typed command cycle
    cmds = ["./auto_aim --detect armor --pnp --ekf",
            "./auto_buff --fit \"a*sin(w*t)+b\"",
            "trtexec --onnx=yolov8n.onnx --fp16",
            "compute-sanitizer ./infer  # 0 errors"]
    CT, slot, cw, cx0, cy0 = 14.0, 3.5, 9.0, 88, 384
    a('<g %s>' % 'opacity="1"')
    a('<text x="64" y="%d" class="m" font-size="15" fill="%s">$</text>' % (cy0, C["ally"]))
    for i, cmd in enumerate(cmds):
        s0, s1 = i * slot, (i + 1) * slot
        w = len(cmd) * cw
        typing = min(1.4, .045 * len(cmd))
        k = [0, s0 / CT, (s0 + typing) / CT, (s1 - .05) / CT, s1 / CT, 1]
        kt = ";".join("%.4f" % x for x in k)
        a('<clipPath id="h-cmd%d"><rect x="%d" y="%d" height="26" width="0">'
          '<animate attributeName="width" values="0;0;%.1f;%.1f;0;0" keyTimes="%s" dur="%ss" repeatCount="indefinite"/>'
          '</rect></clipPath>' % (i, cx0, cy0 - 18, w, w, kt, CT))
        a('<text x="%d" y="%d" class="m" font-size="15" fill="%s" clip-path="url(#h-cmd%d)" xml:space="preserve">%s</text>'
          % (cx0, cy0, C["ink"], i, esc(cmd)))
        a('<rect y="%d" width="9" height="17" fill="%s" opacity="0">'
          '<animate attributeName="x" values="%d;%d;%.1f;%.1f;%d;%d" keyTimes="%s" dur="%ss" repeatCount="indefinite"/>'
          '<animate attributeName="opacity" calcMode="discrete" values="0;1;0" keyTimes="0;%.4f;%.4f" dur="%ss" repeatCount="indefinite"/>'
          '</rect>' % (cy0 - 14, C["ally"], cx0, cx0, cx0 + w + 3, cx0 + w + 3, cx0, cx0, kt, CT, s0 / CT, s1 / CT, CT))
    a("</g>")
    stack = "C++   CUDA   TensorRT   OpenCV   Eigen   ROS2   Unity"
    a('<text x="64" y="432" class="m" font-size="13" fill="%s" xml:space="preserve">%s%s</text>' % (C["dim"], stack, fade_in(1.4, .6)))

    # ── camera OSD ──
    a(corner_brackets(22, 22, W - 22, H - 22, 26, C["dim"], 1.5, 'opacity=".7"'))
    a('<circle cx="52" cy="50" r="5" fill="%s"><animate attributeName="opacity" values="1;.15;1" dur="1.6s" repeatCount="indefinite"/></circle>' % C["enemy"])
    a('<text x="66" y="55" class="m" font-size="12" fill="%s" letter-spacing="1">TRACKING</text>' % C["ink"])
    a('<text x="146" y="55" class="m" font-size="12" fill="%s">cam0  1440x1080  qianli-vision</text>' % C["dim"])
    # optical centre
    a('<path d="M600 %dv10M600 %dv10M%d 300h10M%d 300h10" stroke="%s" opacity=".5"/>'
      % (300 - 22, 300 + 12, 600 - 22, 600 + 12, C["dim"]))

    # telemetry ticker (yaw follows the reticle)
    N = 24
    yaw = [math.degrees(math.atan((tx(T * i / N + LEAD_AIM) - 600) / FOCAL)) for i in range(N)]
    pit = [-1.2 - .35 * math.sin(2 * math.pi * i / N * 2) for i in range(N)]
    rx = W - 52

    def ticker(label, vals, y, fmtv):
        a('<text x="%d" y="%d" text-anchor="end" class="m" font-size="12" fill="%s">%s</text>' % (rx - 86, y, C["dim"], label))
        for i, v in enumerate(vals):
            kt = "0;%.4f;%.4f" % (i / N, (i + 1) / N) if i else "0;%.4f" % (1 / N)
            vv = "0;1;0" if i else "1;0"
            a('<text x="%d" y="%d" text-anchor="end" class="m" font-size="12" fill="%s" opacity="%d">%s'
              '<animate attributeName="opacity" calcMode="discrete" dur="%ss" repeatCount="indefinite" keyTimes="%s" values="%s"/></text>'
              % (rx, y, C["ink"], 1 if i == 0 else 0, fmtv(v), T, kt, vv))

    fmt = lambda v: ("+" if v >= 0 else "\u2212") + "%05.2f\u00b0" % abs(v)
    ticker("yaw", yaw, 55, fmt)
    ticker("pitch", pit, 75, fmt)
    a('<text x="%d" y="95" text-anchor="end" class="m" font-size="12" fill="%s">dist</text>' % (rx - 86, C["dim"]))
    a('<text x="%d" y="95" text-anchor="end" class="m" font-size="12" fill="%s">4.83 m</text>' % (rx, C["ink"]))

    # ── pipeline strip ──
    stages = [("cam", 0.0, .18), ("cuda preproc", .18, .36), ("trt infer", .36, .62), ("PnP", .62, .78),
              ("EKF", .78, .94), ("ballistics", .94, 1.15), ("fire", 1.15, 1.15 + FLIGHT)]
    PT = 3.0
    y0 = H - 46
    total = sum(len(s[0]) for s in stages) * 7.2
    gap = (W - 128 - total) / (len(stages) - 1)
    x = 64.0
    pos = []
    for name, t0, t1 in stages:
        wlen = len(name) * 7.2
        on = C["enemy"] if name == "fire" else C["ally"]
        kt, vals = windows(on, C["dim"], [(t0, t1)], PT)
        a('<text x="%.1f" y="%d" class="m" font-size="12" fill="%s" letter-spacing=".3">%s'
          '<animate attributeName="fill" calcMode="discrete" dur="%ss" repeatCount="indefinite" keyTimes="%s" values="%s"/></text>'
          % (x, y0, C["dim"], name, PT, kt, vals))
        pos.append((x, x + wlen, t0, t1))
        x += wlen + gap
    for (xa0, xa1, _, _), (xb0, _, _, _) in zip(pos, pos[1:]):
        a('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s"/>' % (xa1 + 10, y0 - 4, xb0 - 10, y0 - 4, C["line"]))
    # travelling pulse
    xs = ";".join("%.1f" % ((p[0] + p[1]) / 2) for p in pos)
    kts = ";".join("%.4f" % (p[2] / PT) for p in pos)
    a('<circle cy="%d" r="2.5" fill="%s"><animate attributeName="cx" dur="%ss" repeatCount="indefinite" values="%s;%.1f" keyTimes="%s;1"/></circle>'
      % (y0 + 12, C["ally"], PT, xs, (pos[-1][0] + pos[-1][1]) / 2, kts))
    a('<line x1="64" y1="%d" x2="%d" y2="%d" stroke="%s"/>' % (y0 + 12, W - 64, y0 + 12, C["line"]))

    # ── film: scan sweep, scanlines, vignette ──
    a('<rect width="%d" height="160" fill="url(#h-sweep)"><animate attributeName="y" values="-160;%d" dur="5s" repeatCount="indefinite"/></rect>' % (W, H))
    a('<rect width="%d" height="%d" fill="url(#h-scan)"/>' % (W, H))
    a("</g>")
    a('<rect x=".5" y=".5" width="%d" height="%d" rx="16" fill="none" stroke="%s"/>' % (W - 1, H - 1, C["line"]))
    a("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    out = ROOT / "assets" / "hero.svg"
    out.write_text(build(), encoding="utf-8")
    print("wrote", out, out.stat().st_size, "bytes")
