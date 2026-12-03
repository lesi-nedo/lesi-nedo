"""Build the hand-made cards of the profile README.

    python scripts/build_static.py

Content lives in content.py; edit it there and re-run. The display fonts
(Molot, Emberly) are read from BRAND_FONTS; see svglib.py.
"""

from __future__ import annotations

import content as C
from svglib import (
    BRAND_FONTS, GOLD, INK, PAPER, PINK, RISE_CSS, REDUCED_MOTION, TEAL, TEAL_BRIGHT, VIOLET,
    Doc, Font, chips, grain, num, ofl_path,
)

# ----------------------------------------------------------------- fonts
SORA_300 = Font(ofl_path("Sora[wght].ttf"), wght=300)
SORA_400 = Font(ofl_path("Sora[wght].ttf"), wght=400)
SORA_600 = Font(ofl_path("Sora[wght].ttf"), wght=600)
MONO = Font(ofl_path("JetBrainsMono[wght].ttf"), wght=500, fallback=SORA_400)
MOLOT = Font(BRAND_FONTS / "molot-webfont.woff", fallback=SORA_600, space=0.6)
CAPS = Font(BRAND_FONTS / "Emberly-ExtraBoldNarrow.woff", fallback=SORA_600)

MUTED = "#8c867d"  # readable on both GitHub themes
W = 1280  # design width of full-width cards (shown at ~830 px)


def holo_gradient(doc: Doc, spin: bool = True) -> str:
    gid = doc.uid("holo")
    anim = (
        '<animateTransform attributeName="gradientTransform" type="rotate" '
        'from="0 .5 .5" to="360 .5 .5" dur="9s" repeatCount="indefinite"/>' if spin else ""
    )
    doc.defs.append(
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{PINK}"/><stop offset=".3" stop-color="{GOLD}"/>'
        f'<stop offset=".55" stop-color="{TEAL_BRIGHT}"/><stop offset=".78" stop-color="{VIOLET}"/>'
        f'<stop offset="1" stop-color="{PINK}"/>{anim}</linearGradient>'
    )
    return gid


# ----------------------------------------------------------------- hero


def hero() -> None:
    H = 640
    d = Doc(W, H, "Oleksiy Nedobiychuk, Software Engineer, AI/ML and Reinforcement Learning", C.HERO_BLURB)
    d.css += [
        RISE_CSS,
        "@keyframes spin{to{transform:rotate(360deg)}}",
        ".spin{transform-origin:900px 340px;animation:spin 48s linear infinite}",
        "@keyframes ping{0%{transform:scale(1);opacity:.75}100%{transform:scale(3.2);opacity:0}}",
        ".ping{transform-box:fill-box;transform-origin:center;animation:ping 1.8s ease-out infinite}",
        "@keyframes ticker{to{transform:translateX(-50%)}}",
        ".ticker{animation:ticker 26s linear infinite}",
        "@keyframes blink{50%{opacity:0}}.caret{animation:blink 1.05s steps(1) infinite}",
        "@keyframes breathe{50%{opacity:.35}}.glow{animation:breathe 6s ease-in-out infinite}",
        REDUCED_MOTION,
    ]
    bg = d.uid("bg")
    d.defs.append(
        f'<radialGradient id="{bg}" cx=".82" cy=".22" r=".95">'
        f'<stop offset="0" stop-color="#4a4232"/><stop offset=".45" stop-color="#231f1b"/>'
        f'<stop offset="1" stop-color="{INK}"/></radialGradient>'
    )
    clip = d.uid("clip")
    d.defs.append(f'<clipPath id="{clip}"><rect width="{W}" height="{H}" rx="28"/></clipPath>')
    d.add(f'<g clip-path="url(#{clip})">')
    d.add(f'<rect width="{W}" height="{H}" fill="url(#{bg})"/>')

    # Holographic torus: a rosette of tilted ellipses that slowly turns.
    holo = holo_gradient(d)
    blur = d.uid("blur")
    d.defs.append(f'<filter id="{blur}" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="14"/></filter>')
    ring = "".join(
        f'<ellipse cx="900" cy="340" rx="236" ry="92" transform="rotate({i * 5} 900 340)"/>' for i in range(36)
    )
    for extra, cls, sw, op in ((f' filter="url(#{blur})"', "spin glow", 7, 0.55), ("", "spin", 1.3, 0.85)):
        d.add(
            f'<g transform="translate(900 340) rotate(-18) scale(1 .78) translate(-900 -340)">'
            f'<g class="{cls}" fill="none" stroke="url(#{holo})" stroke-width="{sw}" opacity="{op}"{extra}>{ring}</g></g>'
        )

    grain(d, W, H, 0.10)

    # Top strip, like the website's masthead ticker.
    d.add(f'<rect width="{W}" height="46" fill="#0d0b0a"/>')
    d.add(f'<path d="M0 0h196l-14 46H0z" fill="{PINK}"/>')
    d.add(f'<circle cx="28" cy="23" r="5" fill="{INK}"/>')
    d.text("LESI-NEDO", 44, 29, MONO, 16, INK, ls=0.16)
    tick = d.uid("tick")
    fade = d.uid("fade")
    d.defs.append(
        f'<linearGradient id="{fade}" gradientUnits="userSpaceOnUse" x1="206" x2="876" y1="0" y2="0">'
        f'<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".08" stop-color="#fff"/>'
        f'<stop offset=".9" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="{tick}" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="46">'
        f'<rect x="206" y="0" width="670" height="46" fill="url(#{fade})"/></mask>'
    )
    phrase = "EVERYTHING & NOTHING · YIN & YANG · "
    pw = MONO.width(phrase, 15, 0.2) + 15 * 0.2
    d.add(f'<g mask="url(#{tick})"><g class="ticker">')
    for k in range(int(2 * 640 / pw) + 4):
        d.text(phrase, 220 + k * pw, 29, MONO, 15, PINK, ls=0.2)
    d.add("</g></g>")
    d.text("EST. MMXXIII · FREE OF CHARGE", W - 28, 29, MONO, 15, PAPER, ls=0.16, anchor="end", opacity=0.85)

    x0 = 72
    # Eyebrow pill with a live dot.
    label = "AVAILABLE FOR COLLABORATION · PADUA, ITALY"
    lw = MONO.width(label, 15, 0.16)
    d.add('<g class="rise" style="animation-delay:.05s">')
    d.add(f'<rect x="{x0}" y="92" width="{num(lw + 74)}" height="44" rx="22" fill="#ffffff" fill-opacity=".04" stroke="{PAPER}" stroke-opacity=".14" stroke-width="1.5"/>')
    d.add(f'<circle class="ping" cx="{x0 + 26}" cy="114" r="6" fill="{PINK}"/><circle cx="{x0 + 26}" cy="114" r="6" fill="{PINK}"/>')
    d.text(label, x0 + 46, 119.5, MONO, 15, PAPER, ls=0.16)
    d.add("</g>")

    # Name, sized to its column.
    col = 700
    size = min(150, 150 * col / MOLOT.width("NEDOBIYCHUK", 150))
    d.add('<g class="rise" style="animation-delay:.15s">')
    d.text("OLEKSIY", x0 - 4, 162 + size * 0.86, MOLOT, size, PAPER)
    d.add("</g>")
    d.add('<g class="rise" style="animation-delay:.28s">')
    d.text("NEDOBIYCHUK", x0 - 4, 162 + size * 1.86, MOLOT, size, PINK)
    d.add("</g>")

    y = 162 + size * 1.86 + 62
    d.add('<g class="rise" style="animation-delay:.42s">')
    w1 = d.text("SOFTWARE ENGINEER", x0, y, CAPS, 34, PAPER, ls=0.02)
    d.add(f'<circle cx="{num(x0 + w1 + 22)}" cy="{num(y - 12)}" r="6.5" fill="{TEAL_BRIGHT}"/>')
    d.text("AI/ML & REINFORCEMENT LEARNING", x0 + w1 + 44, y, CAPS, 34, PAPER, ls=0.02)
    d.add("</g>")

    d.add('<g class="rise" style="animation-delay:.55s">')
    last = d.para(C.HERO_BLURB, x0, y + 52, SORA_300, 21, col, 33, PAPER, opacity=0.8)
    lines = SORA_300.wrap(C.HERO_BLURB, 21, col)
    cw = SORA_300.width(lines[-1], 21)
    d.add(f'<rect class="caret" x="{num(x0 + cw + 6)}" y="{num(last - 18)}" width="11" height="22" fill="{PINK}"/>')
    d.add("</g>")

    # Numbers grid.
    gx, gy, tw, th = 836, 150, 196, 214
    d.add('<g class="rise" style="animation-delay:.7s">')
    d.add(f'<rect x="{gx}" y="{gy}" width="{tw * 2}" height="{th * 2}" rx="26" fill="#1c1917" fill-opacity=".72" stroke="{PAPER}" stroke-opacity=".1" stroke-width="1.5"/>')
    tclip = d.uid("tiles")
    d.defs.append(f'<clipPath id="{tclip}"><rect x="{gx}" y="{gy}" width="{tw * 2}" height="{th * 2}" rx="26"/></clipPath>')
    vio = d.uid("vio")
    d.defs.append(
        f'<linearGradient id="{vio}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PINK}" stop-opacity=".55"/>'
        f'<stop offset=".55" stop-color="{VIOLET}" stop-opacity=".25"/><stop offset="1" stop-color="{TEAL}" stop-opacity=".05"/></linearGradient>'
    )
    d.add(f'<g clip-path="url(#{tclip})">')
    d.add(f'<rect x="{gx}" y="{gy}" width="{tw}" height="{th}" fill="{PINK}"/>')
    d.add(f'<rect x="{gx}" y="{gy + th}" width="{tw}" height="{th}" fill="url(#{vio})"/>')
    d.add("</g>")
    d.add(f'<path d="M{gx + tw} {gy}v{th * 2}M{gx} {gy + th}h{tw * 2}" stroke="{PAPER}" stroke-opacity=".1" stroke-width="1.5"/>')
    for i, (big, unit, lab) in enumerate(C.HERO_STATS):
        tx, ty = gx + (i % 2) * tw + 26, gy + (i // 2) * th
        fg = INK if i == 0 else PAPER
        bw = d.text(big, tx, ty + 98, MOLOT, 58, fg)
        if unit:
            d.text(unit, tx + bw + 2, ty + 98, MOLOT, 26, fg)
        for j, ln in enumerate(MONO.wrap(lab.upper(), 13, tw - 46, 0.12)):
            d.text(ln, tx, ty + 140 + j * 21, MONO, 13, fg, ls=0.12, opacity=0.9 if i == 0 else 0.75)
    d.add("</g>")

    d.add("</g>")
    d.add(f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="28" fill="none" stroke="{PAPER}" stroke-opacity=".08" stroke-width="1.5"/>')
    d.save("hero.svg")


# ----------------------------------------------------------------- section titles


def section(num_: str, title: str, kicker: str, slug: str) -> None:
    H = 120
    d = Doc(W, H, f"{num_} {title}: {kicker}")
    d.css += [
        "@keyframes draw{from{stroke-dashoffset:1200}}",
        ".rule{stroke-dasharray:1200;animation:draw 1.6s cubic-bezier(.2,.8,.2,1) both .2s}",
        RISE_CSS,
        REDUCED_MOTION,
    ]
    d.add('<g class="rise">')
    d.text(num_, 0, 46, CAPS, 30, PINK, ls=0.04)
    tw = d.text(title.upper(), 46, 86, MOLOT, 72, PINK)
    d.add("</g>")
    kw = MONO.width(kicker.upper(), 15, 0.18)
    x1, x2 = 46 + tw + 28, W - kw - 28
    d.add(f'<path class="rule" d="M{num(x1)} 62H{num(x2)}" stroke="{PINK}" stroke-width="3" stroke-linecap="round"/>')
    d.add(f'<circle cx="{num(x2)}" cy="62" r="5" fill="{PINK}"/>')
    d.text(kicker.upper(), W, 67, MONO, 15, MUTED, ls=0.18, anchor="end")
    d.save(f"section-{slug}.svg")


# ----------------------------------------------------------------- about facts


def facts() -> None:
    H = 248
    d = Doc(W, H, "Facts and languages", "; ".join(f"{k}: {v}" for k, v in C.FACTS)
            + ". Languages: " + ", ".join(f"{n} {lv}" for n, lv, _ in C.TONGUES))
    d.css += [
        "@keyframes pip{from{opacity:0;transform:scale(.2)}}",
        ".pip{transform-box:fill-box;transform-origin:center;animation:pip .5s cubic-bezier(.3,1.6,.5,1) both}",
        REDUCED_MOTION,
    ]
    d.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="26" fill="{INK}"/>')
    grain(d, W, H, 0.07, rx=26)
    d.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="26" fill="none" stroke="{PAPER}" stroke-opacity=".1" stroke-width="2"/>')
    # Facts: two columns of label/value pairs.
    for i, (k, v) in enumerate(C.FACTS):
        x, y = 48 + (i % 2) * 360, 72 + (i // 2) * 92
        d.text(k.upper(), x, y, MONO, 13, PINK, ls=0.18)
        for j, ln in enumerate(SORA_400.wrap(v, 21, 320)):
            d.text(ln, x, y + 34 + j * 28, SORA_400, 21, PAPER)
    d.add(f'<path d="M790 44V{H - 44}" stroke="{PAPER}" stroke-opacity=".12" stroke-width="1.5"/>')
    d.text("LANGUAGES", 830, 72, MONO, 13, PINK, ls=0.18)
    for i, (name, level, dots) in enumerate(C.TONGUES):
        y = 118 + i * 48
        d.text(name, 830, y, SORA_400, 21, PAPER)
        for p in range(6):
            fill = PINK if p < dots else "none"
            st = "" if p < dots else f' stroke="{PAPER}" stroke-opacity=".35" stroke-width="1.5"'
            d.add(f'<rect class="pip" style="animation-delay:{0.15 + i * 0.25 + p * 0.06:.2f}s" x="{990 + p * 26}" y="{y - 16}" width="17" height="17" rx="4" fill="{fill}"{st}/>')
        d.text(level, W - 48, y, MONO, 16, PAPER, anchor="end", opacity=0.75, ls=0.08)
    d.save("about-facts.svg")


# ----------------------------------------------------------------- experience


def job(i: int, j: dict) -> None:
    pad, inner = 52, W - 14 - 104
    pts = [SORA_400.wrap(p, 20, inner - 34) for p in j["points"]]
    h_points = sum(len(p) * 31 + 14 for p in pts)
    # Measure tags to size the card.
    rows, cx = 1, 0
    for t in j["tags"]:
        w = MONO.width(t, 14, 0.04) + 24
        if cx and cx + w > inner:
            rows, cx = rows + 1, 0
        cx += w + 8
    H = 150 + h_points + rows * 38 + 50
    shadow = TEAL if i % 2 == 0 else PINK
    d = Doc(W, H, f"{j['role']} at {j['company']}, {j['when']}", " ".join(j["points"]))
    d.css += [RISE_CSS, REDUCED_MOTION]
    pw, ph = W - 14, H - 14
    d.add(f'<rect x="14" y="14" width="{pw}" height="{ph}" rx="24" fill="{shadow}"/>')
    d.add(f'<rect x="1.5" y="1.5" width="{pw - 3}" height="{ph - 3}" rx="23" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>')
    d.text(j["role"].upper(), pad, 82, MOLOT, 46, INK)
    d.text(f"{j['company']}  ·  {j['place']}", pad, 120, SORA_600, 19, INK, opacity=0.68)
    ww = MONO.width(j["when"].upper(), 14, 0.14) + 32
    d.add(f'<rect x="{num(pw - pad - ww)}" y="48" width="{num(ww)}" height="38" rx="19" fill="{INK}"/>')
    d.text(j["when"].upper(), pw - pad - ww / 2, 72, MONO, 14, PAPER, ls=0.14, anchor="middle")
    y = 172
    for lines in pts:
        d.add(f'<rect x="{pad}" y="{y - 14}" width="11" height="11" rx="2" fill="{PINK}" transform="rotate(45 {pad + 5.5} {y - 8.5})"/>')
        for k, ln in enumerate(lines):
            d.text(ln, pad + 34, y + k * 31, SORA_400, 20, INK, opacity=0.88)
        y += len(lines) * 31 + 14
    chips(d, pad, y + 4, j["tags"], inner, MONO, 14, INK, "none", stroke=INK, h=32)
    d.save(f"job-{i + 1}.svg")


# ----------------------------------------------------------------- projects


def project_layout(p: dict) -> tuple[list[str], list[str], float]:
    title = MOLOT.wrap(p["title"].upper(), 40, 540)
    text = SORA_300.wrap(p["text"], 19, 548)
    h = 112 + len(title) * 44 + 18 + len(text) * 29 + 104
    return title, text, h


def project(i: int, p: dict, H: float) -> None:
    PW = 640
    title, text, _ = project_layout(p)
    d = Doc(PW, H, f"Project: {p['title']}", p["text"])
    d.css += [
        "@keyframes sheen{to{transform:translateX(640px)}}",
        f".sheen{{animation:sheen 5s cubic-bezier(.6,0,.3,1) infinite {i * 0.7:.1f}s}}",
        REDUCED_MOTION,
    ]
    clip = d.uid("c")
    d.defs.append(f'<clipPath id="{clip}"><rect width="{PW}" height="{H}" rx="26"/></clipPath>')
    holo = holo_gradient(d, spin=False)
    shine = d.uid("s")
    d.defs.append(
        f'<linearGradient id="{shine}"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
    )
    glow = d.uid("g")
    d.defs.append(
        f'<radialGradient id="{glow}" cx="1" cy="0" r=".9"><stop offset="0" stop-color="{[PINK, TEAL, VIOLET][i % 3]}" stop-opacity=".22"/>'
        f'<stop offset="1" stop-color="{INK}" stop-opacity="0"/></radialGradient>'
    )
    d.add(f'<g clip-path="url(#{clip})">')
    d.add(f'<rect width="{PW}" height="{H}" fill="{INK}"/><rect width="{PW}" height="{H}" fill="url(#{glow})"/>')
    grain(d, PW, H, 0.08)
    d.add(f'<rect width="{PW}" height="6" fill="url(#{holo})"/>')
    d.add(f'<rect class="sheen" x="-200" width="160" height="6" fill="url(#{shine})" opacity=".8"/>')
    d.add("</g>")
    d.add(f'<rect x="1" y="1" width="{PW - 2}" height="{H - 2}" rx="25" fill="none" stroke="{PAPER}" stroke-opacity=".1" stroke-width="2"/>')

    d.text(f"NO. {i + 1:02d}", 46, 62, MONO, 14, PINK, ls=0.18)
    d.text(p["tag"].upper(), PW - 46, 62, MONO, 13, PAPER, ls=0.14, anchor="end", opacity=0.6)
    y = 124
    for ln in title:
        d.text(ln, 44, y, MOLOT, 40, PAPER)
        y += 44
    y += 14
    for ln in text:
        d.text(ln, 46, y, SORA_300, 19, PAPER, opacity=0.8)
        y += 29
    fy = H - 52
    cx = 46
    for t in p["stack"]:
        w = MONO.width(t, 13, 0.04) + 22
        d.add(f'<rect x="{num(cx)}" y="{fy - 20}" width="{num(w)}" height="30" rx="15" fill="none" stroke="{PAPER}" stroke-opacity=".28" stroke-width="1.5"/>')
        d.text(t, cx + 11, fy, MONO, 13, PAPER, ls=0.04, opacity=0.85)
        cx += w + 8
    lw = d.text(p["link"].upper(), PW - 46 - 42, fy + 1, CAPS, 21, TEAL_BRIGHT, ls=0.04, anchor="end")
    ax = PW - 46 - 18
    d.add(f'<path d="M{ax - 11} {fy - 7}h20M{ax + 2} {fy - 15}l8 8-8 8" fill="none" stroke="{TEAL_BRIGHT}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    d.save(f"project-{i + 1}.svg")


def projects() -> None:
    hs = [project_layout(p)[2] for p in C.PROJECTS]
    for i, p in enumerate(C.PROJECTS):
        pair = hs[i - i % 2 : i - i % 2 + 2]
        project(i, p, max(pair))


# ----------------------------------------------------------------- toolbox


def toolbox() -> None:
    pad = 52
    label_w = 290
    inner = W - 14 - pad * 2 - label_w
    # Pre-measure row heights.
    heights = []
    for _, items in C.SKILLS:
        rows, cx = 1, 0
        for t in items:
            w = SORA_400.width(t, 17, 0.04) + 24
            if cx and cx + w > inner:
                rows, cx = rows + 1, 0
            cx += w + 8
        heights.append(rows * 40 + 28)
    H = 44 + sum(heights) - 28 + 44 + 14
    d = Doc(W, H, "Skills", "; ".join(f"{g}: {', '.join(items)}" for g, items in C.SKILLS))
    pw, ph = W - 14, H - 14
    d.add(f'<rect x="14" y="14" width="{pw}" height="{ph}" rx="24" fill="{PINK}"/>')
    d.add(f'<rect x="1.5" y="1.5" width="{pw - 3}" height="{ph - 3}" rx="23" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>')
    y = 44
    for k, ((group, items), h) in enumerate(zip(C.SKILLS, heights)):
        if k:
            d.add(f'<path d="M{pad} {y - 14}H{pw - pad}" stroke="{INK}" stroke-opacity=".14" stroke-width="1.5" stroke-dasharray="2 6" stroke-linecap="round"/>')
        d.text(group.upper(), pad, y + 25, CAPS, 25, INK, ls=0.03)
        hi = items[: C.SKILL_HIGHLIGHT.get(group, 0)]
        cx, cy = pad + label_w, y
        for t in items:
            w = SORA_400.width(t, 17, 0.04) + 24
            if cx > pad + label_w and cx + w > pad + label_w + inner:
                cx, cy = pad + label_w, cy + 40
            if t in hi:
                d.add(f'<rect x="{num(cx)}" y="{cy}" width="{num(w)}" height="32" rx="16" fill="{INK}"/>')
                d.text(t, cx + 12, cy + 22, SORA_400, 17, PAPER, ls=0.04)
            else:
                d.add(f'<rect x="{num(cx)}" y="{cy}" width="{num(w)}" height="32" rx="16" fill="none" stroke="{INK}" stroke-opacity=".55" stroke-width="1.5"/>')
                d.text(t, cx + 12, cy + 22, SORA_400, 17, INK, ls=0.04)
            cx += w + 8
        y += h
    d.save("toolbox.svg")


# ----------------------------------------------------------------- buttons


def button(slug: str, label: str, primary: bool = False, note: str | None = None) -> None:
    size = 26
    tw = CAPS.width(label, size, 0.05)
    nw = MONO.width(note, 13, 0.1) + 18 if note else 0
    if primary:
        W_ = tw + 52 + 56
        H_ = 72
        d = Doc(W_ + 8, H_ + 8, label)
        d.add(f'<rect x="8" y="8" width="{num(W_)}" height="{H_}" rx="{H_ / 2}" fill="{TEAL}"/>')
        d.add(f'<rect width="{num(W_)}" height="{H_}" rx="{H_ / 2}" fill="{PINK}"/>')
        d.text(label, 30, 46, CAPS, size, INK, ls=0.05)
        cx = W_ - 36
        d.add(f'<circle cx="{num(cx)}" cy="36" r="26" fill="{INK}"/>')
        d.add(f'<path d="M{num(cx - 9)} 36h18M{num(cx + 2)} 29l7 7-7 7" fill="none" stroke="{PAPER}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    else:
        W_ = tw + 60 + (nw + 10 if note else 0)
        H_ = 72
        d = Doc(W_ + 8, H_ + 8, label + (f" ({note})" if note else ""))
        d.add(f'<rect x="1.5" y="1.5" width="{num(W_ - 3)}" height="{H_ - 3}" rx="{(H_ - 3) / 2}" fill="{INK}" stroke="{PAPER}" stroke-opacity=".25" stroke-width="2"/>')
        d.text(label, 30, 46, CAPS, size, PAPER, ls=0.05)
        if note:
            nx = 30 + tw + 12
            d.add(f'<rect x="{num(nx)}" y="24" width="{num(nw)}" height="24" rx="7" fill="{PINK}"/>')
            d.text(note, nx + nw / 2, 41, MONO, 13, INK, ls=0.1, anchor="middle")
    d.save(f"btn-{slug}.svg")


def buttons() -> None:
    button("write", "WRITE TO ME", primary=True)
    button("linkedin", "LINKEDIN")
    button("cv", "CV", note="PDF")
    # button("blog", "BLOG")  # back when nedo.im is online again


# ----------------------------------------------------------------- footer


def footer() -> None:
    H = 210
    d = Doc(W, H, f"“{C.QUOTE}” — {C.QUOTE_BY}")
    d.css += [
        "@keyframes slide{to{transform:translateX(-50%)}}.mq{animation:slide 40s linear infinite}",
        REDUCED_MOTION,
    ]
    clip = d.uid("c")
    d.defs.append(f'<clipPath id="{clip}"><rect width="{W}" height="{H}" rx="26"/></clipPath>')
    d.add(f'<g clip-path="url(#{clip})"><rect width="{W}" height="{H}" fill="{PINK}"/>')
    grain(d, W, H, 0.12)
    word = "BUILD · LEARN · SHIP · "
    ww = MOLOT.width(word, 64)
    d.add('<g class="mq" opacity=".16">')
    for k in range(int(2 * W / ww) + 3):
        d.text(word, k * ww, 186, MOLOT, 64, INK)
    d.add("</g></g>")
    d.text("“", 46, 104, MOLOT, 110, INK)
    d.para(C.QUOTE, 118, 74, SORA_600, 27, 1060, 38, INK)
    d.text(f"— {C.QUOTE_BY.upper()}", 118, 74 + 38 * (len(SORA_600.wrap(C.QUOTE, 27, 1060)) - 1) + 46, MONO, 15, INK, ls=0.18, opacity=0.75)
    d.save("footer.svg")


if __name__ == "__main__":
    hero()
    for args in C.SECTIONS:
        section(*args)
    facts()
    for i, j in enumerate(C.JOBS):
        job(i, j)
    projects()
    toolbox()
    buttons()
    footer()
    print("static cards written to assets/")
