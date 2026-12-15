#!/usr/bin/env python3
"""Render the SVG artwork for the Dimash357 profile README.

    python scripts/build_profile.py static     # event timeline and typing line
    python scripts/build_profile.py activity   # metrics + contribution ridgeline (needs GITHUB_TOKEN)

Standard library only, so the workflow needs no installs.
"""
import base64
import json
import math
import os
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONTS = ASSETS / "fonts"
LOGIN = os.environ.get("PROFILE_LOGIN", "Dimash357")

# Deep forest greens, white type, one pale jade accent.
C = dict(
    bg="#0C1F17",      # forest night
    panel="#10281E",
    line="#1F4434",    # hairlines, tag borders
    ink="#F3F8F5",     # white text
    muted="#A3BDAE",   # secondary text
    jade="#8FD4A8",    # accent
    deep="#3E7A5C",    # far ridges, bars
)

_ARM = ("M0 -5 L0 -14 M0 -14 C0 -22 -6 -26 -11 -24 C-15 -22 -14 -16 -10 -16 "
        "M0 -14 C0 -22 6 -26 11 -24 C15 -22 14 -16 10 -16")
HORN = "".join(f'<path d="{_ARM}" transform="rotate({a})"/>' for a in (0, 90, 180, 270)) + \
    '<path d="M0 -5 L5 0 L0 5 L-5 0 Z"/>'


def mark(x, y, scale, color, width):
    """Koshkar-muiz, the Kazakh ram's horn ornament, used as the profile's mark."""
    return (f'<g transform="translate({x} {y}) scale({scale})" fill="none" stroke="{color}" '
            f'stroke-width="{width / scale:.2f}" stroke-linecap="round" stroke-linejoin="round">{HORN}</g>')


def font_css(*names):
    faces = {
        "display": ("unbounded-300.woff2", 300, "Unbounded"),
        "display4": ("unbounded-400.woff2", 400, "Unbounded"),
        "body": ("manrope-400.woff2", 400, "Manrope"),
        "body6": ("manrope-600.woff2", 600, "Manrope"),
        "mono": ("jetbrains-mono-400.woff2", 400, "JetBrains Mono"),
    }
    out = []
    for n in names:
        f, w, fam = faces[n]
        data = base64.b64encode((FONTS / f).read_bytes()).decode()
        out.append(f"@font-face{{font-family:'{fam}';font-weight:{w};"
                   f"src:url(data:font/woff2;base64,{data}) format('woff2');}}")
    return "".join(out)


DISPLAY = "font-family:'Unbounded',sans-serif"
BODY = "font-family:'Manrope',sans-serif"
MONO = "font-family:'JetBrains Mono',monospace"
REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def smooth(points):
    """Catmull-Rom through points -> cubic Bezier commands (no initial M)."""
    d = []
    for i in range(len(points) - 1):
        p0 = points[i - 1] if i else points[i]
        p1, p2 = points[i], points[i + 1]
        p3 = points[i + 2] if i + 2 < len(points) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}")
    return " ".join(d)


def wrap(text, limit):
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > limit:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + [cur] if cur else lines


def write(name, svg):
    (ASSETS / name).write_text(svg, encoding="utf-8")
    print("wrote", name)

# ------------------------------------------------------------------ typing

ROLE = "BACKEND DEVELOPER \u00b7 CYBERSECURITY ENTHUSIAST \u00b7 CTF PLAYER"


def typing(color):
    """The role line typed out, held, erased, on a loop. Transparent background.
    Runs even with reduced motion turned on, at the owner's request."""
    fs, cw = 18, 18 * 0.6
    n = len(ROLE)
    W, H = int(n * cw + 40), 40
    x0 = (W - n * cw) / 2
    T = 11.0
    t_type, t_hold, t_erase = 3.6, 7.6, 8.8      # seconds
    pc = lambda t: t / T * 100
    rules, spans = [], []
    for i, ch in enumerate(ROLE):
        on = pc(t_type * (i + 1) / n)
        off = pc(t_hold + (t_erase - t_hold) * (n - i) / n)
        rules.append(f".c{i}{{animation:c{i} {T}s linear infinite}}"
                     f"@keyframes c{i}{{0%,{on:.2f}%{{fill-opacity:0}}{on + .01:.2f}%,{off:.2f}%{{fill-opacity:1}}"
                     f"{off + .01:.2f}%,100%{{fill-opacity:0}}}}")
        spans.append(f'<tspan class="c{i}">{esc(ch)}</tspan>')
    end = n * cw
    css = font_css("mono") + "".join(rules) + f"""
text tspan{{fill-opacity:0}}
.cur{{animation:move {T}s infinite,blink 1s steps(1) infinite}}
@keyframes move{{0%{{transform:translateX(0);animation-timing-function:steps({n})}}
{pc(t_type):.2f}%{{transform:translateX({end:.1f}px)}}
{pc(t_hold):.2f}%{{transform:translateX({end:.1f}px);animation-timing-function:steps({n})}}
{pc(t_erase):.2f}%,100%{{transform:translateX(0)}}}}
@keyframes blink{{50%{{opacity:0}}}}"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">{esc(ROLE)}</title>
<style>{css}</style>
<text x="{x0:.1f}" y="26" fill="{color}" style="{MONO};font-size:{fs}px;white-space:pre" xml:space="preserve">{''.join(spans)}</text>
<rect class="cur" x="{x0 + 1:.1f}" y="10" width="2.5" height="21" fill="{color}"/>
</svg>
"""


# ------------------------------------------------------------------ whoami

WHOAMI = [("Name", "Dimash Sarsen"), ("Location", "Almaty, Kazakhstan"), ("Role", "Backend Developer"),
          ("Education", "IT Student"), ("Focus", "Python & Cybersecurity"),
          ("Team", "sing88larity / CTF member"), ("English", "C1"), ("Status", "Building & Learning")]

STACK = [
    ("Languages", ["Python", "SQL", "JavaScript", "HTML", "CSS"]),
    ("Backend and databases", ["Django", "FastAPI", "REST API", "SQLAlchemy", "PostgreSQL", "SQLite"]),
    ("Infrastructure", ["Linux", "Docker", "Git", "GitHub", "Pytest", "Postman"]),
    ("Cybersecurity", ["Burp Suite", "Wireshark", "OWASP Top 10", "Cisco Packet Tracer", "Hack The Box"]),
    ("AI and automation", ["LLM API integration", "Whisper", "FFmpeg"]),
]


def whoami():
    W = 1200
    pad, mid = 36, 590
    # right column first, to know the height
    rx, rw = mid + 34, W - mid - 34 - pad
    fs, cw = 15, 15 * 0.6
    y = 96
    right = ""
    for label, items in STACK:
        right += f'<text x="{rx}" y="{y}" fill="{C["muted"]}" style="{BODY};font-size:16px">{esc(label)}</text>'
        y += 14
        x = rx
        for it in items:
            w = len(it) * cw + 26
            if x + w > rx + rw:
                x, y = rx, y + 40
            right += (f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="30" rx="8" fill="{C["panel"]}" stroke="{C["line"]}" stroke-width="1.2"/>'
                      f'<text x="{x + w / 2:.0f}" y="{y + 20}" text-anchor="middle" fill="{C["jade"]}" style="{MONO};font-size:{fs}px">{esc(it)}</text>')
            x += w + 8
        y += 30 + 34
    H = max(y - 10, 440)
    # left column: terminal
    lx, ly = pad + 26, 100
    step = (H - pad - 30 - ly - 44) / len(WHOAMI)
    left = (f'<text class="ln" style="animation-delay:.1s;{MONO};font-size:17px" x="{lx}" y="{ly}" fill="{C["ink"]}">'
            f'<tspan fill="{C["jade"]}">dimash@localhost</tspan><tspan fill="{C["muted"]}">:~$</tspan> whoami</text>')
    for k, (key, val) in enumerate(WHOAMI):
        yy = ly + 44 + k * step
        val_svg = esc(val).replace("&amp;", f'</tspan><tspan fill="{C["jade"]}">&amp;</tspan><tspan>')
        left += (f'<text class="ln" style="animation-delay:{.45 + k * .12:.2f}s;{MONO};font-size:17px" x="{lx}" y="{yy:.0f}" xml:space="preserve">'
                 f'<tspan fill="{C["jade"]}">&gt; </tspan><tspan fill="{C["muted"]}">{key:<10}</tspan><tspan fill="{C["muted"]}">: </tspan>'
                 f'<tspan fill="{C["ink"]}"><tspan>{val_svg}</tspan></tspan></text>')
    cy = ly + 44 + len(WHOAMI) * step
    left += (f'<text class="ln" style="animation-delay:{.45 + len(WHOAMI) * .12:.2f}s;{MONO};font-size:17px" x="{lx}" y="{cy:.0f}">'
             f'<tspan fill="{C["jade"]}">dimash@localhost</tspan><tspan fill="{C["muted"]}">:~$</tspan></text>'
             f'<rect class="cur" x="{lx + 20 * 10.2:.0f}" y="{cy - 15:.0f}" width="10" height="19" fill="{C["jade"]}"/>')
    css = font_css("body", "mono", "display") + """
.ln{opacity:0;animation:in .35s ease-out forwards}@keyframes in{to{opacity:1}}
.cur{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">whoami and tech stack</title>
<desc id="d">{esc('; '.join(f'{k}: {v}' for k, v in WHOAMI))}. Stack: {esc('; '.join(f'{l}: ' + ', '.join(i) for l, i in STACK))}.</desc>
<style>{css}</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{C['bg']}" stroke="{C['line']}" stroke-width="1.5"/>
<rect x="{pad}" y="{pad - 2}" width="{mid - pad}" height="{H - 2 * pad + 4}" rx="14" fill="{C['panel']}" stroke="{C['line']}" stroke-width="1.2"/>
<text x="{lx}" y="62" fill="{C['ink']}" style="{DISPLAY};font-weight:300;font-size:20px">whoami</text>
<text x="{rx}" y="62" fill="{C['ink']}" style="{DISPLAY};font-weight:300;font-size:20px">tech_stack</text>
<line x1="{lx}" y1="74" x2="{mid - 26}" y2="74" stroke="{C['line']}"/>
<line x1="{rx}" y1="74" x2="{W - pad}" y2="74" stroke="{C['line']}"/>
{left}{right}
</svg>
"""


# ------------------------------------------------------------------ pointer


def pointer(color):
    """'My projects are pinned below' with a cascading down arrow. Transparent background."""
    W, H = 420, 120
    chev = "".join(
        f'<path class="v v{i}" d="M{W / 2 - 16} {62 + i * 14} L{W / 2} {76 + i * 14} L{W / 2 + 16} {62 + i * 14}" '
        f'fill="none" stroke="{color}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
        for i in range(3))
    css = font_css("mono") + """
.v{opacity:.15;animation:cascade 1.8s ease-in-out infinite}
.v1{animation-delay:.2s}.v2{animation-delay:.4s}
@keyframes cascade{0%,100%{opacity:.15;transform:translateY(0)}40%{opacity:1;transform:translateY(4px)}}"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">My projects are pinned below</title>
<style>{css}</style>
<text x="{W / 2}" y="34" text-anchor="middle" fill="{color}" style="{MONO};font-size:17px">my projects are pinned below</text>
{chev}
</svg>
"""


# --------------------------------------------------------------- events

EVENTS = [
    ("2026", "ORTAQ Hackathon", "Top 5 of ~100 teams, QORGAU 360", True),
    ("2026", "BCC Open SuperApp Hackathon", "Participant, top 5", False),
    ("2026", "Decentrathon 6.0", "Participant, top 10", False),
    ("2026", "IC Group Night Hackathon", "Participant", False),
    ("2024", "KazHackStan", "Attendee", False),
]


def events():
    W, row, top = 1000, 56, 26
    H = top + row * len(EVENTS) + 8
    lx = 130
    rows, prev = "", None
    for i, (yr, name, res, star) in enumerate(EVENTS):
        y = top + row * i + 24
        if yr != prev:
            rows += f'<text x="40" y="{y + 6}" fill="{C["muted"]}" style="{MONO};font-size:17px">{yr}</text>'
            prev = yr
        if star:
            rows += (f'<rect x="150" y="{y - 22}" width="{W - 174}" height="44" rx="12" fill="{C["jade"]}" fill-opacity=".09" stroke="{C["jade"]}" stroke-opacity=".35"/>'
                     f'<circle class="ping" cx="{lx}" cy="{y}" r="7" fill="none" stroke="{C["jade"]}" stroke-width="1.5"/>'
                     f'<circle cx="{lx}" cy="{y}" r="6.5" fill="{C["jade"]}"/>')
        else:
            rows += f'<circle cx="{lx}" cy="{y}" r="5.5" fill="{C["bg"]}" stroke="{C["jade"]}" stroke-width="2"/>'
        d = f"animation-delay:{0.2 + i * 0.12:.2f}s;"
        rows += (f'<text class="ev" style="{d}{DISPLAY};font-weight:400;font-size:20px" x="166" y="{y + 7}" fill="{C["ink"]}">{esc(name)}</text>'
                 f'<text class="ev" style="{d}{BODY};font-weight:{600 if star else 400};font-size:18px" x="{W - 40}" y="{y + 6}" text-anchor="end" fill="{C["jade"] if star else C["muted"]}">{esc(res)}</text>')
    y0, y1 = top + 24, top + row * (len(EVENTS) - 1) + 24
    css = font_css("display4", "body", "body6", "mono") + f"""
.rail{{stroke-dasharray:1 1;stroke-dashoffset:1;animation:draw 1.4s ease-out forwards}}@keyframes draw{{to{{stroke-dashoffset:0}}}}
.ev{{opacity:0;animation:fade .6s ease-out forwards}}@keyframes fade{{to{{opacity:1}}}}
.ping{{transform-box:fill-box;transform-origin:center;animation:ping 3s ease-out 1.5s infinite}}
@keyframes ping{{0%{{transform:scale(1);opacity:.9}}100%{{transform:scale(2.6);opacity:0}}}}
{REDUCED}
@media (prefers-reduced-motion: reduce){{.rail{{stroke-dashoffset:0}}.ev{{opacity:1}}}}"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">Hackathons and events</title>
<desc id="d">{esc('; '.join(f'{y} {n}: {r}' for y, n, r, _ in EVENTS))}.</desc>
<style>{css}</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{C['bg']}" stroke="{C['line']}" stroke-width="1.5"/>
<line class="rail" pathLength="1" x1="{lx}" y1="{y0}" x2="{lx}" y2="{y1}" stroke="{C['deep']}" stroke-width="2"/>
{rows}
</svg>
"""


# ---------------------------------------------------------------- activity

QUERY = """query($login:String!){user(login:$login){
 contributionsCollection{contributionCalendar{totalContributions
  weeks{contributionDays{date contributionCount weekday}}}}
 repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100){
  totalCount nodes{stargazerCount languages(first:10){edges{size node{name}}}}}}}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload:
        sys.exit(f"GraphQL error: {payload['errors']}")
    return payload["data"]["user"]


def summarize(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = sorted((d for w in cal["weeks"] for d in w["contributionDays"]), key=lambda d: d["date"])
    longest = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        longest = max(longest, run)
    langs, stars = {}, 0
    for n in user["repositories"]["nodes"]:
        stars += n["stargazerCount"]
        for e in n["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    return dict(days=days, total=cal["totalContributions"], longest=longest,
                active=sum(1 for d in days if d["contributionCount"]),
                repos=user["repositories"]["totalCount"], stars=stars, langs=langs)


def activity(s):
    W, H = 1200, 470
    days = s["days"]
    x0, x1, top = 110, 1140, 60
    gap, amp = 27, 60
    weeks = {}
    if days:
        start = date.fromisoformat(days[0]["date"])
        start -= timedelta(days=(start.weekday() + 1) % 7)
        for d in days:
            dt = date.fromisoformat(d["date"])
            weeks[((dt - start).days // 7, d["weekday"])] = (d["contributionCount"], dt)
    nweeks = max([k[0] for k in weeks] + [52]) + 1
    counts = sorted(v[0] for v in weeks.values() if v[0])
    cap = max(counts[int(len(counts) * 0.95)] if counts else 1, 1)
    dx = (x1 - x0) / (nweeks - 1)
    order = [0, 6, 5, 4, 3, 2, 1]  # Sun at the back, Mon in front
    names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    best = max(weeks.items(), key=lambda kv: kv[1][0]) if weeks else None
    paths, labels, beacon = [], [], ""
    for row, wd in enumerate(order):
        base = top + row * gap + 60
        raw = [amp * math.sqrt(min(weeks.get((w, wd), (0, None))[0], cap) / cap) for w in range(nweeks)]
        k = (1, 2, 4, 2, 1)
        hs = [min(amp, sum(k[j] * raw[i + j - 2] for j in range(5) if 0 <= i + j - 2 < nweeks) /
                  sum(k[j] for j in range(5) if 0 <= i + j - 2 < nweeks) * 1.6) for i in range(nweeks)]
        pts = [(x0 - 30, base)] + [(x0 + w * dx, base - hs[w]) for w in range(nweeks)] + [(x1 + 20, base)]
        d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f} " + smooth(pts) + " Z"
        front = row == len(order) - 1
        stroke = C["ink"] if front else (C["jade"] if row > 2 else C["deep"])
        op = 0.95 if front else 0.5 + row * 0.07
        haze = ["#183A2B", "#16352780", "#15322A", "#13301F", "#122C21", "#0F251B", C["bg"]][row]
        haze = haze[:7]
        if front:
            paths.append(f'<path d="{d}" fill="{C["bg"]}"/><path d="{d}" fill="url(#glow)"/>')
        paths.append(f'<path class="ridge" style="animation-delay:{row * 0.18:.2f}s" pathLength="1" d="{d}" '
                     f'fill="{haze if not front else "none"}" stroke="{stroke}" stroke-opacity="{op:.2f}" stroke-width="1.5"/>')
        labels.append(f'<text x="{x0 - 50}" y="{base + 5}" text-anchor="end" fill="{C["muted"]}" style="{MONO};font-size:13px">{names[wd]}</text>')
        if best and best[0][1] == wd and best[1][0]:
            bx, by = x0 + best[0][0] * dx, base - hs[best[0][0]]
            anchor = "end" if bx > 900 else "start"
            tx = bx - 14 if anchor == "end" else bx + 14
            beacon = (f'<g class="beacon"><circle class="ping" cx="{bx:.0f}" cy="{by:.0f}" r="7" fill="none" stroke="{C["jade"]}" stroke-width="1.5"/>'
                      f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="4.5" fill="{C["jade"]}"/>'
                      f'<text x="{tx:.0f}" y="{by - 12:.0f}" text-anchor="{anchor}" fill="{C["jade"]}" stroke="{C["bg"]}" stroke-width="6" paint-order="stroke" '
                      f'style="{BODY};font-weight:600;font-size:16px">Busiest day: {best[1][0]} contributions, {best[1][1].strftime("%-d %b %Y")}</text></g>')
    months, seen = "", set()
    for (w, wd), (c, dt) in sorted(weeks.items()):
        if dt.day <= 7 and (dt.year, dt.month) not in seen and w > 0:
            seen.add((dt.year, dt.month))
            months += (f'<line x1="{x0 + w * dx:.0f}" y1="{top + 30}" x2="{x0 + w * dx:.0f}" y2="{top + 6 * gap + 66}" stroke="{C["line"]}" stroke-opacity=".45" stroke-dasharray="2 5"/>'
                       f'<text x="{x0 + w * dx:.0f}" y="{top + 6 * gap + 84}" text-anchor="middle" fill="{C["muted"]}" '
                       f'style="{MONO};font-size:13px">{dt.strftime("%b")}</text>')
    sy = 430
    stats = [(f'{s["total"]:,}', "contributions this year"), (str(s["active"]), "active days"),
             (f'{s["longest"]} days', "longest streak"), (str(s["repos"]), "public repositories")]
    stat_svg = "".join(
        f'<text x="{60 + i * 280}" y="{sy}" fill="{C["ink"]}" style="{DISPLAY};font-weight:300;font-size:30px">{esc(v)}</text>'
        f'<text x="{60 + i * 280}" y="{sy + 26}" fill="{C["muted"]}" style="{BODY};font-size:16px">{esc(l)}</text>'
        + (f'<line x1="{30 + i * 280}" y1="{sy - 28}" x2="{30 + i * 280}" y2="{sy + 30}" stroke="{C["line"]}"/>' if i else "")
        for i, (v, l) in enumerate(stats))
    lang_svg, total_b = "", sum(s["langs"].values())
    if total_b:
        shades = [C["jade"], C["ink"], C["deep"], C["line"]]
        lx, parts = 0, []
        for i, (name, size) in enumerate(sorted(s["langs"].items(), key=lambda kv: -kv[1])[:4]):
            parts.append(f"{name} {size / total_b * 100:.0f}%")
            w = 1080 * size / total_b
            lang_svg += f'<rect x="{60 + lx:.1f}" y="{sy - 72}" width="{max(w - 2, 1):.1f}" height="6" rx="3" fill="{shades[i]}"/>'
            lx += w
        lx2 = 60
        for i, part in enumerate(parts):
            lang_svg += (f'<circle cx="{lx2 + 5}" cy="{sy - 89}" r="5" fill="{shades[i]}"/>'
                         f'<text x="{lx2 + 16}" y="{sy - 84}" fill="{C["muted"]}" style="{MONO};font-size:14px">{esc(part)}</text>')
            lx2 += 36 + len(part) * 8.4
    empty = ""
    if not days:
        stat_svg = ""
        empty = (f'<text x="{W / 2}" y="190" text-anchor="middle" fill="{C["muted"]}" style="{BODY};font-size:20px">'
                 f'Waiting for the first sync with GitHub</text>')
    css = font_css("display", "body", "body6", "mono") + f"""
.ridge{{stroke-dasharray:1 1;stroke-dashoffset:1;animation:draw 2.4s cubic-bezier(.3,.6,.2,1) forwards}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
.beacon{{opacity:0;animation:fade .6s ease-out 3s forwards}}@keyframes fade{{to{{opacity:1}}}}
.ping{{transform-box:fill-box;transform-origin:center;animation:ping 3.2s ease-out 3s infinite}}
@keyframes ping{{0%{{transform:scale(.4);opacity:.9}}100%{{transform:scale(3.2);opacity:0}}}}
{REDUCED}
@media (prefers-reduced-motion: reduce){{.ridge{{stroke-dashoffset:0}}.beacon{{opacity:1}}}}"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">A year of contributions as a mountain range</title>
<desc id="d">{esc(s['total'])} contributions in the last year across {esc(s['active'])} active days. Longest streak {esc(s['longest'])} days. {esc(s['repos'])} public repositories.</desc>
<style>{css}</style>
<defs><linearGradient id="glow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C['jade']}" stop-opacity=".22"/><stop offset="1" stop-color="{C['jade']}" stop-opacity="0"/></linearGradient></defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{C['bg']}" stroke="{C['line']}" stroke-width="1.5"/>
{mark(W - 70, 50, .75, C['jade'], 1.8)}
<text x="60" y="58" fill="{C['ink']}" style="{DISPLAY};font-weight:300;font-size:24px">A year in commits</text>
<g>{''.join(paths)}</g>
{''.join(labels)}{months}{beacon}{empty}
<line x1="60" y1="{sy - 110}" x2="1140" y2="{sy - 110}" stroke="{C['line']}" stroke-width="1"/>
{lang_svg}{stat_svg}
</svg>
"""


def sample_user():
    import random
    random.seed(3)
    today, days = date.today(), []
    for i in range(364, -1, -1):
        dt = today - timedelta(days=i)
        c = random.choice([0, 0, 0, 1, 2, 3, 5, 8]) if random.random() < 0.6 else 0
        days.append(dict(date=dt.isoformat(), contributionCount=c, weekday=(dt.weekday() + 1) % 7))
    return dict(contributionsCollection=dict(contributionCalendar=dict(
        totalContributions=sum(d["contributionCount"] for d in days), weeks=[dict(contributionDays=days)])),
        repositories=dict(totalCount=0, nodes=[dict(stargazerCount=0, languages=dict(edges=[
            dict(size=60, node=dict(name="Python")), dict(size=20, node=dict(name="JavaScript")),
            dict(size=12, node=dict(name="HTML")), dict(size=8, node=dict(name="CSS"))]))]))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "static"
    if mode == "static":
        write("events.svg", events())
        write("whoami.svg", whoami())
        write("typing2-dark.svg", typing(C["jade"]))
        write("typing2-light.svg", typing("#2B5C44"))
        write("pointer-dark.svg", pointer(C["jade"]))
        write("pointer-light.svg", pointer("#2B5C44"))
    elif mode == "activity":
        write("activity.svg", activity(summarize(fetch())))
    elif mode == "placeholder":
        write("activity.svg", activity(dict(days=[], total=0, longest=0, active=0, repos=0, stars=0, langs={})))
    elif mode == "sample":  # local preview only, never committed
        Path(sys.argv[2]).write_text(activity(summarize(sample_user())))
    else:
        sys.exit(f"unknown mode {mode}")


if __name__ == "__main__":
    main()
