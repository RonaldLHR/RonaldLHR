"""Generate the animated SVGs used by the profile README.

Run from the repository root:  python tools/generate.py
Everything is plain SVG + CSS/SMIL, so GitHub renders it without JavaScript.
"""
import base64
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ICONS = ASSETS / "icons"

NIGHT = "#05070f"
PANEL = "#0f1a33"
CYAN = "#5cc8f2"
PINK = "#ff3d81"
WHITE = "#e8fbff"
MONO = "'Cascadia Mono','JetBrains Mono','Fira Code',Consolas,monospace"

random.seed(7)


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def write(name, svg):
    (ASSETS / name).write_text(svg, encoding="utf-8")
    print(f"{name}: {len(svg.encode()) // 1024} KB")


# ---------------------------------------------------------------- hero

def rot(p, ax, ay, az):
    x, y, z = p
    # around X
    y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
    # around Y
    x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
    # around Z
    x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
    return x, y, z


def torus_frame(phase, cx, cy, scale, R=1.0, r=0.42, meridians=18, parallels=9):
    """Wireframe torus spinning around its own axis; returns (front_d, back_d)."""
    tilt = (math.radians(62), math.radians(-18), 0)
    lines = []
    for i in range(meridians):
        u = 2 * math.pi * (i + phase) / meridians
        pts = []
        for k in range(15):
            v = 2 * math.pi * k / 14
            pts.append(((R + r * math.cos(v)) * math.cos(u), (R + r * math.cos(v)) * math.sin(u), r * math.sin(v)))
        lines.append(pts)
    for j in range(parallels):
        v = 2 * math.pi * j / parallels
        pts = []
        for k in range(41):
            u = 2 * math.pi * k / 40
            pts.append(((R + r * math.cos(v)) * math.cos(u), (R + r * math.cos(v)) * math.sin(u), r * math.sin(v)))
        lines.append(pts)

    front, back = [], []
    for pts in lines:
        proj = []
        for p in pts:
            x, y, z = rot(p, *tilt)
            f = 3.2 / (3.2 - z)  # perspective
            proj.append((cx + x * scale * f, cy + y * scale * f, z))
        for a, b in zip(proj, proj[1:]):
            seg = f"M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}"
            (front if (a[2] + b[2]) / 2 >= 0 else back).append(seg)
    return "".join(front), "".join(back)


def frames_css(cls, count, period):
    """Classic flipbook: every frame is visible for 1/count of the period."""
    step = 100 / count
    return (
        f".{cls}{{opacity:0;animation:{cls} {period}s steps(1) infinite}}"
        f"@keyframes {cls}{{0%{{opacity:1}}{step:.3f}%,100%{{opacity:0}}}}"
    )


KATAKANA = "アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワン01{}<>/=;"


def rain(width, height, cols, x0=0):
    out = []
    for c in range(cols):
        x = x0 + c * (width / cols) + random.uniform(-4, 4)
        n = random.randint(10, 22)
        dur = random.uniform(5, 11)
        delay = -random.uniform(0, dur)
        chars = []
        for k in range(n):
            ch = random.choice(KATAKANA)
            op = 0.12 + 0.75 * (k / n) ** 2
            fill = WHITE if k == n - 1 else CYAN
            chars.append(f'<tspan x="{x:.0f}" dy="18" fill="{fill}" fill-opacity="{op:.2f}">{esc(ch)}</tspan>')
        out.append(
            f'<text class="drop" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s" '
            f'y="0">{"".join(chars)}</text>'
        )
    return "\n".join(out)


def scramble_frames(target, count):
    """Strings that slowly resolve into the target text."""
    pool = "#$%&*+<>/\\|=?!01アカサタナハマヤラ"
    frames = []
    for f in range(count):
        resolved = int(len(target) * f / (count - 1))
        s = "".join(
            ch if (i < resolved or ch == " ") else random.choice(pool)
            for i, ch in enumerate(target)
        )
        frames.append(s)
    frames[-1] = target
    return frames


def hero():
    W, H = 1200, 520
    n_frames = 10
    css = [
        f"text{{font-family:{MONO}}}",
        ".drop{animation-name:drop;animation-timing-function:linear;animation-iteration-count:infinite}",
        "@keyframes drop{from{transform:translateY(-420px)}to{transform:translateY(560px)}}",
        frames_css("tf", n_frames, 1.4),
        ".spin{transform-origin:850px 270px;animation:spin 9s ease-in-out infinite}",
        "@keyframes spin{0%,100%{transform:rotate(-10deg)}50%{transform:rotate(10deg)}}",
        ".breathe{transform-origin:850px 270px;animation:breathe 6s ease-in-out infinite}",
        "@keyframes breathe{0%,100%{transform:scale(1)}50%{transform:scale(1.06)}}",
        ".core{transform-origin:850px 270px;animation:core 2.4s ease-in-out infinite}",
        "@keyframes core{0%,100%{transform:scale(.85);opacity:.7}50%{transform:scale(1.15);opacity:1}}",
        ".ring{transform-origin:850px 270px;animation:ring 3s ease-out infinite}",
        ".ring.r2{animation-delay:-1s}.ring.r3{animation-delay:-2s}",
        "@keyframes ring{from{transform:scale(.2);opacity:.9}to{transform:scale(2.4);opacity:0}}",
        ".orb{animation:orb 7s linear infinite}",
        "@keyframes orb{from{transform:rotate(0)}to{transform:rotate(360deg)}}",
        ".sweep{animation:sweep 5s linear infinite}",
        "@keyframes sweep{from{transform:translateY(-60px)}to{transform:translateY(580px)}}",
        ".blink{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}",
        ".gR{animation:gR 6s steps(1) infinite}.gC{animation:gC 6s steps(1) infinite}",
        "@keyframes gR{0%,91%,100%{transform:translate(0,0)}92%{transform:translate(-7px,2px)}95%{transform:translate(5px,-2px)}97%{transform:translate(-2px,1px)}}",
        "@keyframes gC{0%,91%,100%{transform:translate(0,0)}92%{transform:translate(7px,-2px)}95%{transform:translate(-5px,2px)}97%{transform:translate(2px,-1px)}}",
        ".hud{animation:hud 3s ease-in-out infinite}@keyframes hud{0%,100%{opacity:.45}50%{opacity:1}}",
    ]

    # torus flipbook
    torus = []
    for f in range(n_frames):
        fr, bk = torus_frame(f / n_frames, 850, 270, 165)
        torus.append(
            f'<g class="tf" style="animation-delay:{-1.4 * (n_frames - f) / n_frames:.3f}s">'
            f'<path d="{bk}" stroke="{PINK}" stroke-opacity=".35" stroke-width="1.1"/>'
            f'<path d="{fr}" stroke="{CYAN}" stroke-width="1.6" filter="url(#glow)"/></g>'
        )

    # name decoding: 14 scramble frames, then the name holds until the loop restarts
    name = "RONALD XAVIER"
    sc = scramble_frames(name, 14)
    period, step = 9.0, 0.09
    dec = []
    for i, s in enumerate(sc):
        start = i * step / period * 100
        end = (i + 1) * step / period * 100 if i < len(sc) - 1 else 99.5
        css.append(
            f"@keyframes n{i}{{0%{{opacity:0}}{max(start - .001, 0):.3f}%{{opacity:0}}"
            f"{start:.3f}%{{opacity:1}}{end:.3f}%{{opacity:1}}{end + .001:.3f}%,100%{{opacity:0}}}}"
            f".n{i}{{animation:n{i} {period}s steps(1) infinite}}"
        )
        dec.append(
            f'<text class="n{i}" x="70" y="250" font-size="64" font-weight="800" fill="{WHITE}" '
            f'textLength="540" lengthAdjust="spacingAndGlyphs">{esc(s)}</text>'
        )
    glitch = (
        f'<g class="n{len(sc) - 1}">'
        f'<text class="gR" x="70" y="250" font-size="64" font-weight="800" fill="{PINK}" fill-opacity=".8" textLength="540" lengthAdjust="spacingAndGlyphs">{name}</text>'
        f'<text class="gC" x="70" y="250" font-size="64" font-weight="800" fill="{CYAN}" fill-opacity=".8" textLength="540" lengthAdjust="spacingAndGlyphs">{name}</text>'
        f'</g>'
    )

    # orbiting particles around the portal
    particles = []
    for k in range(7):
        a = 360 * k / 7
        rr = random.choice([210, 240, 265])
        dur = random.uniform(6, 14)
        particles.append(
            f'<g class="orb" style="transform-origin:850px 270px;animation-duration:{dur:.1f}s;animation-delay:{-dur * k / 7:.1f}s">'
            f'<circle cx="{850 + rr}" cy="270" r="{random.choice([2, 2.5, 3])}" fill="{random.choice([CYAN, PINK, WHITE])}" filter="url(#glow)"/></g>'
        )

    stars = "".join(
        f'<circle cx="{random.randint(0, W)}" cy="{random.randint(0, H)}" r="{random.choice([.6, .9, 1.2])}" '
        f'fill="{WHITE}" opacity="{random.uniform(.2, .8):.2f}"/>'
        for _ in range(90)
    )

    corner = lambda x, y, sx, sy: (
        f'<path d="M{x} {y + 26 * sy}V{y}H{x + 26 * sx}" fill="none" stroke="{CYAN}" stroke-width="2.5"/>'
    )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Ronald Xavier: a wireframe portal spins while the name decodes out of falling code">
<defs>
  <radialGradient id="bg" cx=".7" cy=".5" r=".9">
    <stop offset="0" stop-color="#1b1446"/><stop offset=".45" stop-color="{PANEL}"/><stop offset="1" stop-color="{NIGHT}"/>
  </radialGradient>
  <radialGradient id="coreG" cx=".5" cy=".5" r=".5">
    <stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="{CYAN}"/><stop offset=".6" stop-color="{PINK}" stop-opacity=".35"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="rainFade" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".25" stop-color="#fff"/><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <mask id="rainMask"><rect width="{W}" height="{H}" fill="url(#rainFade)"/></mask>
  <linearGradient id="sweepG" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".18"/>
  </linearGradient>
  <linearGradient id="shade" x1="0" x2="1"><stop offset="0" stop-color="{NIGHT}" stop-opacity=".7"/><stop offset=".5" stop-color="{NIGHT}" stop-opacity=".45"/><stop offset=".75" stop-color="{NIGHT}" stop-opacity="0"/></linearGradient>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" fill-opacity=".25"/></pattern>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="3.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="bigglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<style>{"".join(css)}</style>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
{stars}
<g mask="url(#rainMask)" font-size="15">
{rain(W, H, 44)}
</g>
<rect width="{W}" height="{H}" fill="url(#shade)"/>

<!-- portal -->
<circle cx="850" cy="270" r="150" fill="{PINK}" opacity=".18" filter="url(#bigglow)"/>
<g fill="none" stroke="{CYAN}" stroke-width="1.5">
  <circle class="ring" cx="850" cy="270" r="40"/><circle class="ring r2" cx="850" cy="270" r="40"/><circle class="ring r3" cx="850" cy="270" r="40"/>
</g>
<g class="breathe"><g class="spin" fill="none">
{"".join(torus)}
</g></g>
<circle class="core" cx="850" cy="270" r="46" fill="url(#coreG)"/>
{"".join(particles)}

<!-- identity -->
<text x="72" y="150" font-size="14" fill="{CYAN}" letter-spacing="4" class="hud">// INCOMING TRANSMISSION</text>
{glitch}
{"".join(dec)}
<text x="72" y="296" font-size="19" fill="{CYAN}" letter-spacing="2">software · automation · security</text>
<text x="72" y="330" font-size="15" fill="{WHITE}" fill-opacity=".6">Java developer in the making @ IFBA</text>
<text x="72" y="380" font-size="15" fill="{PINK}">&gt; building things that feel like magic<tspan class="blink" fill="{WHITE}">█</tspan></text>

<!-- HUD -->
{corner(24, 24, 1, 1)}{corner(W - 24, 24, -1, 1)}{corner(24, H - 24, 1, -1)}{corner(W - 24, H - 24, -1, -1)}
<text x="52" y="56" font-size="12" fill="{CYAN}" fill-opacity=".8">SYS.ONLINE ▮ NODE: RonaldLHR</text>
<text x="{W - 52}" y="56" font-size="12" fill="{CYAN}" fill-opacity=".8" text-anchor="end">REALITY.DRIVER v2077 ▮ <tspan fill="{PINK}" class="hud">DREAMING</tspan></text>
<text x="52" y="{H - 44}" font-size="12" fill="{WHITE}" fill-opacity=".45">UPTIME ∞ · COFFEE 97% · BUGS SLAIN 4096</text>
<text x="{W - 52}" y="{H - 44}" font-size="12" fill="{WHITE}" fill-opacity=".45" text-anchor="end">PORTAL.SPIN = TRUE</text>

<rect class="sweep" width="{W}" height="60" fill="url(#sweepG)"/>
<rect width="{W}" height="{H}" fill="url(#scan)"/>
</g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="none" stroke="#1f3260" stroke-width="2"/>
</svg>'''
    write("hero.svg", svg)


# ------------------------------------------------------------ terminal

CHAR_W = 9.6


def terminal():
    W, H = 920, 452
    cycle = 22
    PROMPT = "ronald@night-city:~$ "
    script = [
        ("cmd", "whoami"),
        ("out", "ronald xavier · systems analysis & development @ IFBA", CYAN),
        ("cmd", "cat focus.txt"),
        ("out", "java · spring boot · clean code · automation · security", CYAN),
        ("cmd", "ls ~/builds"),
        ("out", "berg-bot  bot-xml-gms  boleto-pdf-generator  clone-tabnews", CYAN),
        ("cmd", "./dream --lucid"),
        ("out", "[██████████] 100%  subconscious mounted · reality patched", "#ffd166"),
        ("cmd", "echo $NEXT_MOVE"),
        ("out", "> shipping code that does the boring work for people", PINK),
    ]
    rows, clips = [], []
    t, y = 0.6, 78
    for i, item in enumerate(script):
        if item[0] == "cmd":
            text = item[1]
            full = PROMPT + text
            pw = len(PROMPT) * CHAR_W
            tw = len(text) * CHAR_W
            typing = len(text) * 0.07
            vals = ";".join(f"{pw + k * CHAR_W:.1f}" for k in range(len(text))) + f";{W}"
            clips.append(
                f'<clipPath id="c{i}"><rect x="0" y="{y - 20}" width="0" height="28">'
                f'<set attributeName="width" to="{pw:.1f}" begin="loop.begin+{t:.2f}s"/>'
                f'<animate attributeName="width" values="{vals}" calcMode="discrete" '
                f'begin="loop.begin+{t + .35:.2f}s" dur="{typing:.2f}s" fill="freeze"/>'
                f'<set attributeName="width" to="0" begin="loop.begin+{cycle - .4}s"/>'
                f'</rect></clipPath>'
            )
            rows.append(
                f'<text x="28" y="{y}" clip-path="url(#c{i})" textLength="{len(full) * CHAR_W:.1f}" lengthAdjust="spacingAndGlyphs">'
                f'<tspan fill="{PINK}">ronald@night-city</tspan><tspan fill="#8aa0c8">:~$ </tspan><tspan fill="{WHITE}">{text}</tspan></text>'
            )
            t += .35 + typing + .25
            y += 28
        else:
            _, text, color = item
            text_x = text.replace("&", "&amp;").replace(">", "&gt;")
            clips.append(
                f'<clipPath id="c{i}"><rect x="0" y="{y - 20}" width="0" height="28">'
                f'<set attributeName="width" to="{W}" begin="loop.begin+{t:.2f}s"/>'
                f'<set attributeName="width" to="0" begin="loop.begin+{cycle - .4}s"/>'
                f'</rect></clipPath>'
            )
            rows.append(
                f'<text x="28" y="{y}" clip-path="url(#c{i})" fill="{color}" textLength="{len(text) * CHAR_W:.1f}" lengthAdjust="spacingAndGlyphs">{text_x}</text>'
            )
            t += .5
            y += 38

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="A terminal types whoami, focus, builds and a lucid dream">
<defs>
  <pattern id="scan" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="3" height="1" fill="#000" fill-opacity=".25"/></pattern>
  <radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>
  <linearGradient id="edge" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{PINK}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
  {"".join(clips)}
</defs>
<style>text{{font-family:{MONO};font-size:16px}}.cur{{animation:b 1s steps(1) infinite}}@keyframes b{{50%{{opacity:0}}}}</style>
<rect width="0" height="0"><animate id="loop" attributeName="width" from="0" to="0" dur="{cycle}s" begin="0s;loop.end"/></rect>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="#080d1a" stroke="url(#edge)" stroke-width="2"/>
<path d="M1 40V15a14 14 0 0 1 14-14h{W - 30}a14 14 0 0 1 14 14v25z" fill="{PANEL}"/>
<circle cx="26" cy="20" r="6.5" fill="#ff5f57"/><circle cx="48" cy="20" r="6.5" fill="#febc2e"/><circle cx="70" cy="20" r="6.5" fill="#28c840"/>
<text x="{W / 2}" y="25" text-anchor="middle" fill="#8aa0c8" style="font-size:13px">ronald@night-city — dreamshell</text>
{"".join(rows)}
<text x="28" y="{y}" fill="{PINK}" style="font-size:16px">ronald@night-city<tspan fill="#8aa0c8">:~$ </tspan><tspan class="cur" fill="{WHITE}">█</tspan></text>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="url(#scan)"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="url(#vig)"/>
</svg>'''
    write("terminal.svg", svg)


# --------------------------------------------------------------- orbit

def icon(name):
    data = base64.b64encode((ICONS / f"{name}.svg").read_bytes()).decode()
    return f"data:image/svg+xml;base64,{data}"


def orbit():
    W, H = 1000, 520
    cx, cy = 500, 260
    rings = [
        (170, 62, 22, ["spring-original", "python-original", "docker-original"]),
        (300, 108, 34, ["postgresql-original", "javascript-original", "mysql-original", "django-plain"]),
        (430, 150, 48, ["php-original", "html5-original", "css3-original"]),
    ]
    defs, body = [], []
    for ri, (rx, ry, dur, names) in enumerate(rings):
        pid = f"o{ri}"
        d = f"M{cx - rx} {cy}a{rx} {ry} 0 1 0 {2 * rx} 0a{rx} {ry} 0 1 0 {-2 * rx} 0"
        defs.append(f'<path id="{pid}" d="{d}"/>')
        body.append(
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{CYAN}" stroke-opacity=".35" stroke-width="1.2" stroke-dasharray="4 7">'
            f'<animate attributeName="stroke-dashoffset" from="0" to="{-110 if ri % 2 else 110}" dur="6s" repeatCount="indefinite"/></ellipse>'
        )
        for k, n in enumerate(names):
            begin = -dur * k / len(names)
            body.append(
                f'<g><animateMotion dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite"><mpath href="#{pid}"/></animateMotion>'
                f'<circle r="27" fill="{WHITE}" fill-opacity=".95" filter="url(#glow)"/>'
                f'<circle r="27" fill="none" stroke="{CYAN}" stroke-width="2"/>'
                f'<image href="{icon(n)}" x="-17" y="-17" width="34" height="34"/></g>'
            )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Tech stack orbiting a Java core: Spring, Python, Docker, PostgreSQL, JavaScript, MySQL, Django, PHP, HTML5, CSS3">
<defs>
  {"".join(defs)}
  <radialGradient id="sunG" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff"/><stop offset=".35" stop-color="{CYAN}" stop-opacity=".9"/><stop offset=".7" stop-color="{PINK}" stop-opacity=".3"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></radialGradient>
  <radialGradient id="bg" cx=".5" cy=".5" r=".7"><stop offset="0" stop-color="#1b1446"/><stop offset=".6" stop-color="{PANEL}"/><stop offset="1" stop-color="{NIGHT}"/></radialGradient>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<style>text{{font-family:{MONO}}}.pulse{{transform-origin:{cx}px {cy}px;animation:p 3s ease-in-out infinite}}@keyframes p{{0%,100%{{transform:scale(.9)}}50%{{transform:scale(1.12)}}}}</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="url(#bg)" stroke="#1f3260" stroke-width="2"/>
<text x="34" y="44" font-size="13" fill="{CYAN}" letter-spacing="3">// TECH STACK · GRAVITATIONAL VIEW</text>
<text x="{W - 34}" y="{H - 26}" font-size="12" fill="{WHITE}" fill-opacity=".45" text-anchor="end">everything orbits java</text>
{"".join(body)}
<circle class="pulse" cx="{cx}" cy="{cy}" r="95" fill="url(#sunG)"/>
<circle cx="{cx}" cy="{cy}" r="44" fill="{WHITE}" filter="url(#glow)"/>
<image href="{icon("java-original")}" x="{cx - 32}" y="{cy - 34}" width="64" height="64"/>
</svg>'''
    write("orbit.svg", svg)


# -------------------------------------------------------------- footer

def footer():
    W, H = 1200, 150
    pts, x = [], 0
    while x <= W:
        if 520 < x < 680:
            y = 75 + random.choice([-48, 42, -30, 24, -8, 6])
        else:
            y = 75 + random.uniform(-3, 3)
        pts.append(f"{x:.0f},{y:.0f}")
        x += 12 if 520 < x < 680 else 24
    line = " ".join(pts)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="A heartbeat line: still dreaming, still compiling">
<defs>
  <linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{PINK}"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>
  <filter id="glow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<style>text{{font-family:{MONO}}}.ekg{{stroke-dasharray:2600;animation:ekg 4s linear infinite}}@keyframes ekg{{from{{stroke-dashoffset:2600}}to{{stroke-dashoffset:-2600}}}}</style>
<polyline points="{line}" fill="none" stroke="#1f3260" stroke-width="2"/>
<polyline class="ekg" points="{line}" fill="none" stroke="url(#ln)" stroke-width="3" filter="url(#glow)"/>
<text x="{W / 2}" y="140" text-anchor="middle" font-size="13" fill="{WHITE}" fill-opacity=".5" letter-spacing="3">STILL DREAMING · STILL COMPILING</text>
</svg>'''
    write("footer.svg", svg)


# ------------------------------------------------------------ projects

LANG = {"Python": "#3572A5", "Java": "#b07219", "JavaScript": "#f1e05a"}


def wrap(text, width):
    lines, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    lines.append(cur)
    return lines


def card(slug, title, desc, lang, tags, accent, delay):
    W, H = 480, 250
    body = "".join(
        f'<text x="28" y="{112 + i * 21}" font-size="14" fill="{WHITE}" fill-opacity=".78">{esc(l)}</text>'
        for i, l in enumerate(wrap(desc, 49)[:4])
    )
    x = 28
    pills = []
    for t in tags:
        w = len(t) * 7.4 + 20
        pills.append(
            f'<rect x="{x}" y="200" width="{w:.0f}" height="24" rx="12" fill="{accent}" fill-opacity=".12" stroke="{accent}" stroke-opacity=".6"/>'
            f'<text x="{x + w / 2:.0f}" y="216" font-size="12" fill="{accent}" text-anchor="middle">{esc(t)}</text>'
        )
        x += w + 8
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}: {esc(desc)}">
<defs>
  <linearGradient id="edge" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="{H}">
    <stop offset="0" stop-color="{accent}"/><stop offset=".5" stop-color="{PINK}"/><stop offset="1" stop-color="{CYAN}"/>
    <animateTransform attributeName="gradientTransform" type="rotate" from="0 {W / 2} {H / 2}" to="360 {W / 2} {H / 2}" dur="6s" begin="{delay}s" repeatCount="indefinite"/>
  </linearGradient>
  <linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <radialGradient id="bg" cx="1" cy="0" r="1.1"><stop offset="0" stop-color="{accent}" stop-opacity=".22"/><stop offset=".6" stop-color="{PANEL}"/><stop offset="1" stop-color="{NIGHT}"/></radialGradient>
  <clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
  <pattern id="grid" width="22" height="22" patternUnits="userSpaceOnUse"><path d="M22 0H0V22" fill="none" stroke="{CYAN}" stroke-opacity=".06"/></pattern>
</defs>
<style>text{{font-family:{MONO}}}.sh{{animation:sh 5s ease-in-out infinite;animation-delay:{delay}s}}@keyframes sh{{0%,60%{{transform:translateX(-260px) skewX(-20deg)}}100%{{transform:translateX(620px) skewX(-20deg)}}}}.dot{{animation:d 2s ease-in-out infinite}}@keyframes d{{50%{{opacity:.3}}}}</style>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>
  <rect class="sh" x="0" y="0" width="160" height="{H}" fill="url(#shine)"/>
</g>
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="15" fill="none" stroke="url(#edge)" stroke-width="2.5"/>
<path d="M28 38h14l4 5h16v20H28z" fill="none" stroke="{accent}" stroke-width="2"/>
<text x="74" y="58" font-size="21" font-weight="700" fill="{WHITE}">{esc(title)}</text>
<text x="74" y="80" font-size="11" fill="{accent}" letter-spacing="1.5">RonaldLHR/{esc(slug)}</text>
{body}
{"".join(pills)}
<circle class="dot" cx="{W - 110}" cy="212" r="6" fill="{LANG[lang]}"/>
<text x="{W - 98}" y="217" font-size="13" fill="{WHITE}" fill-opacity=".8">{lang}</text>
</svg>'''
    write(f"card-{slug}.svg", svg)


PROJECTS = [
    ("berg-bot", "BergBot", "Fiscal e-mail robot: watches an IMAP inbox, digs XML invoices out of attachments, zip files and Drive links, then files them. It grew into my capstone project.",
     "Python", ["IMAP", "XML", "Drive"], CYAN),
    ("bot-xml-gms", "Bot-XML-GMS", "Downloads XML, SPED files and accounting reports from an ERP on its own, so nobody has to click through it. Layered architecture, selectors in YAML.",
     "Python", ["RPA", "Playwright", "YAML"], PINK),
    ("BoletoPdfGenerator", "Boleto Generator", "Desktop app that issues bank slips for several banks and exports them as PDF. Java, Swing UI, iText and the Builder pattern.",
     "Java", ["Swing", "iText", "Builder"], "#ffb454"),
    ("clone-tabnews", "TabNews Clone", "Rebuilding tabnews.com.br from scratch while following the curso.dev course, with tests and linting from day one.",
     "JavaScript", ["Next.js", "React", "Jest"], "#9b8cff"),
]


def projects():
    for i, p in enumerate(PROJECTS):
        card(*p, delay=-i * 1.2)


# ------------------------------------------------------------ timeline

def timeline():
    W, H = 1100, 330
    stops = [
        ("2022", "Hello, GitHub", "first commit, first bugs"),
        ("2023", "IFBA · web", "PHP, MySQL, HTML/CSS"),
        ("2024", "Java & Django", "logic, OOP, Python web"),
        ("2025", "Android + bots", "Kotlin apps, XML automation"),
        ("2026", "BergBot capstone", "Java, Spring, security"),
    ]
    period = 10
    xs = [110 + i * 220 for i in range(len(stops))]
    path = f"M{xs[0]} 150 " + " ".join(
        f"C{a + 70} {100 if i % 2 == 0 else 200} {b - 70} {100 if i % 2 == 0 else 200} {b} 150"
        for i, (a, b) in enumerate(zip(xs, xs[1:]))
    )
    css = [f"text{{font-family:{MONO}}}"]
    nodes = []
    for i, ((year, title, sub), x) in enumerate(zip(stops, xs)):
        at = i / (len(stops) - 1) * 80  # percent of the period when the pulse arrives
        css.append(
            f"@keyframes k{i}{{0%,{max(at - .1, 0):.1f}%{{opacity:.25}}{at:.1f}%{{opacity:1}}"
            f"{at + 6:.1f}%,95%{{opacity:1}}100%{{opacity:.25}}}}"
            f".k{i}{{animation:k{i} {period}s linear infinite}}"
            f"@keyframes h{i}{{0%,{max(at - .1, 0):.1f}%{{transform:scale(.4);opacity:0}}{at:.1f}%{{transform:scale(1);opacity:.9}}{at + 8:.1f}%,100%{{transform:scale(2.6);opacity:0}}}}"
            f".h{i}{{transform-origin:{x}px 150px;animation:h{i} {period}s ease-out infinite}}"
        )
        ty = 72 if i % 2 == 0 else 232
        nodes.append(
            f'<circle class="h{i}" cx="{x}" cy="150" r="14" fill="none" stroke="{CYAN}" stroke-width="2"/>'
            f'<g class="k{i}">'
            f'<circle cx="{x}" cy="150" r="11" fill="{NIGHT}" stroke="{CYAN}" stroke-width="3" filter="url(#glow)"/>'
            f'<circle cx="{x}" cy="150" r="4.5" fill="{PINK}"/>'
            f'<text x="{x}" y="{ty}" text-anchor="middle" font-size="22" font-weight="800" fill="{CYAN}">{year}</text>'
            f'<text x="{x}" y="{ty + 26}" text-anchor="middle" font-size="15" fill="{WHITE}">{esc(title)}</text>'
            f'<text x="{x}" y="{ty + 46}" text-anchor="middle" font-size="12" fill="{WHITE}" fill-opacity=".55">{esc(sub)}</text>'
            f'</g>'
        )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Journey: 2022 GitHub, 2023 IFBA web, 2024 Java and Django, 2025 Android and bots, 2026 BergBot capstone">
<defs>
  <linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>
  <radialGradient id="bg" cx=".5" cy=".5" r=".8"><stop offset="0" stop-color="#151a3d"/><stop offset="1" stop-color="{NIGHT}"/></radialGradient>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <path id="route" d="{path}"/>
</defs>
<style>{"".join(css)}</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="url(#bg)" stroke="#1f3260" stroke-width="2"/>
<text x="30" y="36" font-size="13" fill="{CYAN}" letter-spacing="3">// JOURNEY.LOG</text>
<use href="#route" fill="none" stroke="#1f3260" stroke-width="6" stroke-linecap="round"/>
<use href="#route" fill="none" stroke="url(#ln)" stroke-width="2.5" stroke-dasharray="2 10" stroke-linecap="round">
  <animate attributeName="stroke-dashoffset" from="0" to="-120" dur="3s" repeatCount="indefinite"/>
</use>
<g filter="url(#glow)">
  <circle r="7" fill="#fff"/><circle r="16" fill="{PINK}" fill-opacity=".35"/>
  <animateMotion dur="{period}s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.8;1" calcMode="linear"><mpath href="#route"/></animateMotion>
</g>
{"".join(nodes)}
<text x="{W - 30}" y="{H - 18}" font-size="12" fill="{WHITE}" fill-opacity=".45" text-anchor="end">next stop: loading...</text>
</svg>'''
    write("timeline.svg", svg)


if __name__ == "__main__":
    hero()
    terminal()
    orbit()
    footer()
    projects()
    timeline()
