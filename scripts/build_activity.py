"""Build assets/activity.svg from the GitHub GraphQL API.

    GITHUB_TOKEN=... python scripts/build_activity.py

Runs daily in .github/workflows/activity.yml. Uses only open-licensed fonts,
so it needs nothing outside this repository. Locally it falls back to the
token of the GitHub CLI (`gh auth token`).
"""

from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import urllib.request

from svglib import (
    GOLD, INK, PAPER, PINK, REDUCED_MOTION, TEAL_BRIGHT, VIOLET, Doc, Font, grain, num, ofl_path,
)

LOGIN = os.environ.get("PROFILE_LOGIN", "lesi-nedo")
# Generated or markup files that would drown out the code.
SKIP_LANGS = {"Jupyter Notebook", "HTML", "CSS", "TeX", "Makefile", "CMake", "Dockerfile", "Batchfile"}
LANG_COLORS = [PINK, TEAL_BRIGHT, GOLD, VIOLET, "#ff8a5c", PAPER]
MUTED = "#8c867d"

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def token() -> str:
    for var in ("STATS_TOKEN", "GITHUB_TOKEN"):
        if os.environ.get(var):
            return os.environ[var]
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()


def fetch() -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token()}", "Content-Type": "application/json", "User-Agent": "readme-builder"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        out = json.load(r)
    if out.get("errors"):
        raise SystemExit(f"GraphQL error: {out['errors']}")
    return out["data"]["user"]


def streaks(days: list[tuple[str, int]]) -> tuple[int, int]:
    longest = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current = 0
    seq = days[:-1] if days and days[-1][1] == 0 else days  # today may still be empty
    for _, c in reversed(seq):
        if not c:
            break
        current += 1
    return current, longest


def main() -> None:
    user = fetch()
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    current, longest = streaks(days)
    best = max(days, key=lambda d: d[1]) if days else ("", 0)
    repos = user["repositories"]
    stars = sum(n["stargazerCount"] for n in repos["nodes"])

    sizes: dict[str, int] = {}
    for n in repos["nodes"]:
        for e in n["languages"]["edges"]:
            name = e["node"]["name"]
            if name not in SKIP_LANGS:
                sizes[name] = sizes.get(name, 0) + e["size"]
    total = sum(sizes.values()) or 1
    ranked = sorted(sizes.items(), key=lambda kv: -kv[1])
    langs = ranked[:6]
    rest = sum(v for _, v in ranked[6:])
    if rest:
        langs.append(("Other", rest))

    render(cal["totalContributions"], weeks, days, current, longest, best, repos["totalCount"], stars, langs, total)


def render(total_contrib, weeks, days, current, longest, best, n_repos, stars, langs, total) -> None:
    anton = Font(ofl_path("Anton-Regular.ttf"))
    mono = Font(ofl_path("JetBrainsMono[wght].ttf"), wght=500)
    sora = Font(ofl_path("Sora[wght].ttf"), wght=400)

    W, H = 1280, 560
    pad = 56
    lang_text = ", ".join(f"{n} {v / total:.0%}" for n, v in langs)
    d = Doc(
        W, H, f"GitHub activity: {total_contrib} contributions in the last 12 months",
        f"Current streak {current} days, longest {longest} days. {n_repos} public repositories. Languages: {lang_text}.",
    )
    d.css += [
        "@keyframes grow{from{transform:scaleY(0)}}",
        ".bar{transform-box:fill-box;transform-origin:center;animation:grow .9s cubic-bezier(.2,.9,.2,1) both}",
        "@keyframes fill{from{transform:scaleX(0)}}",
        ".seg{transform-box:fill-box;transform-origin:left;animation:fill 1.1s cubic-bezier(.2,.9,.2,1) both .4s}",
        REDUCED_MOTION,
    ]
    d.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="26" fill="{INK}"/>')
    grain(d, W, H, 0.07, rx=26)
    d.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="26" fill="none" stroke="{PAPER}" stroke-opacity=".1" stroke-width="2"/>')

    # Headline numbers.
    d.text(f"{total_contrib:,}", pad - 2, 132, anton, 92, PINK)
    d.text("CONTRIBUTIONS · LAST 12 MONTHS", pad, 166, mono, 13, PAPER, ls=0.16, opacity=0.7)
    cols = [
        (f"{current}", "DAY STREAK NOW"),
        (f"{longest}", "LONGEST STREAK"),
        (f"{best[1]}", "BEST DAY"),
        (f"{n_repos}", "PUBLIC REPOS"),
    ]
    cw = 168
    for i, (big, lab) in enumerate(cols):
        x = W - pad - (len(cols) - i) * cw + 24
        d.add(f'<path d="M{x - 24} 70V160" stroke="{PAPER}" stroke-opacity=".12" stroke-width="1.5"/>')
        d.text(big, x, 128, anton, 54, PAPER)
        d.text(lab, x, 162, mono, 12, PAPER, ls=0.14, opacity=0.6)

    # Weekly contributions as a mirrored waveform.
    grad = d.uid("wave")
    d.defs.append(
        f'<linearGradient id="{grad}" gradientUnits="userSpaceOnUse" x1="{pad}" x2="{W - pad}" y1="0" y2="0"><stop offset="0" stop-color="{PINK}"/>'
        f'<stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{TEAL_BRIGHT}"/></linearGradient>'
    )
    mid, amp = 290, 74
    n = len(weeks) or 1
    step = (W - 2 * pad) / n
    bw = max(4.0, step * 0.62)
    peak = max(weeks) if weeks and max(weeks) else 1
    d.add(f'<path d="M{pad} {mid}H{W - pad}" stroke="{PAPER}" stroke-opacity=".12" stroke-width="1.5"/>')
    d.add(f'<g fill="url(#{grad})">')
    for i, c in enumerate(weeks):
        h = 3 if c == 0 else 6 + (amp - 6) * (c / peak) ** 0.6
        x = pad + i * step + (step - bw) / 2
        op = ".22" if c == 0 else "1"
        d.add(
            f'<rect class="bar" style="animation-delay:{i * 0.012:.3f}s" x="{num(x)}" y="{num(mid - h)}" '
            f'width="{num(bw)}" height="{num(2 * h)}" rx="{num(bw / 2)}" opacity="{op}"/>'
        )
    d.add("</g>")
    # Month ticks.
    first_days = [w_days[0] for w_days in (days[k : k + 7] for k in range(0, len(days), 7))]
    seen = None
    for i, (date, _) in enumerate(first_days):
        m = date[:7]
        if m != seen and i < n - 2:
            seen = m
            if i == 0:
                continue
            label = dt.date.fromisoformat(date).strftime("%b").upper()
            d.text(label, pad + i * step, mid + amp + 34, mono, 12, PAPER, ls=0.14, opacity=0.45)

    # Languages, by bytes in public repositories.
    y = 440
    d.text("LANGUAGES · PUBLIC REPOS, BY CODE SIZE", pad, y, mono, 13, PAPER, ls=0.16, opacity=0.7)
    if stars:
        d.text(f"{stars} STARS", W - pad, y, mono, 13, GOLD, ls=0.16, anchor="end")
    bar_y, bar_w = y + 22, W - 2 * pad
    clip = d.uid("lc")
    d.defs.append(f'<clipPath id="{clip}"><rect x="{pad}" y="{bar_y}" width="{bar_w}" height="14" rx="7"/></clipPath>')
    d.add(f'<g clip-path="url(#{clip})"><g class="seg">')
    x = pad
    for k, (name, v) in enumerate(langs):
        w = bar_w * v / total
        color = MUTED if name == "Other" else LANG_COLORS[k % len(LANG_COLORS)]
        d.add(f'<rect x="{num(x)}" y="{bar_y}" width="{num(w + 0.5)}" height="14" fill="{color}"/>')
        x += w
    d.add("</g></g>")
    x = pad
    for k, (name, v) in enumerate(langs):
        color = MUTED if name == "Other" else LANG_COLORS[k % len(LANG_COLORS)]
        d.add(f'<circle cx="{num(x + 6)}" cy="{bar_y + 52}" r="6" fill="{color}"/>')
        w = d.text(name, x + 20, bar_y + 58, sora, 17, PAPER)
        pw = d.text(f"{v / total:.0%}", x + 20 + w + 8, bar_y + 58, mono, 14, PAPER, opacity=0.55)
        x += 20 + w + 8 + pw + 30

    d.save("activity.svg")
    print(f"activity.svg: {total_contrib} contributions, {len(langs)} languages")


if __name__ == "__main__":
    main()
