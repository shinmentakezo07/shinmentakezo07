#!/usr/bin/env python3
"""Build the profile README SVG assets from live GitHub data.

Run from anywhere with the `gh` CLI authenticated as shinmentakezo07:
    python3 .github/scripts/build_assets.py

Writes every file under assets/ (hero, sheet, wiwia, battlelog, hanko,
headers, connect, footer). Deterministic given the same GitHub data.
"""
import datetime
import json
import math
import os
import random
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)

U = "shinmentakezo07"
INK, PAPER, RED, GOLD = "#0b0b0d", "#f1e9d6", "#e63946", "#d4a017"
PAPER2 = "#e8d9b5"

BR = ("'Yuji Syuku','Shippori Mincho','Hiragino Mincho ProN','Yu Mincho',"
      "'Noto Serif CJK JP','Noto Serif JP',serif")
MO = ("'JetBrains Mono','Fira Code','SFMono-Regular',Consolas,"
      "'Liberation Mono',monospace")
IM = "Impact,'Bebas Neue','Arial Narrow','Arial Black',sans-serif"

REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"

HALFTONE = f'''<pattern id="ht" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
<circle cx="4" cy="4" r="1.6" fill="{INK}" opacity=".18"/></pattern>
<filter id="rough" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".04" numOctaves="3" seed="4"/><feDisplacementMap in="SourceGraphic" scale="6"/></filter>
<filter id="brush"><feTurbulence type="fractalNoise" baseFrequency=".02 .3" numOctaves="2" seed="2"/><feDisplacementMap in="SourceGraphic" scale="9"/></filter>
<filter id="glow"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="paper"><feTurbulence baseFrequency=".9" numOctaves="2" seed="9"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .08 0"/><feComposite in2="SourceGraphic" operator="in"/></filter>
<symbol id="petal" viewBox="-10 -10 20 20"><path d="M0 -9 C7 -6 7 4 0 9 C-7 4 -7 -6 0 -9Z" fill="{RED}"/></symbol>
<symbol id="blossom" viewBox="-14 -14 28 28"><g fill="{RED}">
<path d="M0 -11 C5 -8 5 -2 0 0 C-5 -2 -5 -8 0 -11Z"/>
<path d="M0 -11 C5 -8 5 -2 0 0 C-5 -2 -5 -8 0 -11Z" transform="rotate(72)"/>
<path d="M0 -11 C5 -8 5 -2 0 0 C-5 -2 -5 -8 0 -11Z" transform="rotate(144)"/>
<path d="M0 -11 C5 -8 5 -2 0 0 C-5 -2 -5 -8 0 -11Z" transform="rotate(216)"/>
<path d="M0 -11 C5 -8 5 -2 0 0 C-5 -2 -5 -8 0 -11Z" transform="rotate(288)"/>
</g><circle r="2.4" fill="{GOLD}"/></symbol>'''

WASHI = f'''<pattern id="wf" width="160" height="160" patternUnits="userSpaceOnUse">
<g stroke="{INK}" stroke-width=".8" opacity=".06" fill="none">
<path d="M10 20 q30 -12 60 0"/><path d="M80 60 q40 14 70 -6"/>
<path d="M20 100 q40 -18 80 4"/><path d="M110 130 q20 -10 44 2"/>
<path d="M40 150 q24 -8 50 0"/><path d="M120 20 q18 8 34 -2"/>
</g></pattern>'''

SEIGAIHA = f'''<pattern id="sg" width="40" height="20" patternUnits="userSpaceOnUse">
<g fill="none" stroke="{INK}" stroke-width="1.1" opacity=".2">
<path d="M0 20 A20 20 0 0 1 40 20"/><path d="M5 20 A15 15 0 0 1 35 20"/>
<path d="M10 20 A10 10 0 0 1 30 20"/><path d="M15 20 A5 5 0 0 1 25 20"/>
<path d="M-20 10 A20 20 0 0 1 20 10"/><path d="M-15 10 A15 15 0 0 1 15 10"/>
<path d="M-10 10 A10 10 0 0 1 10 10"/><path d="M-5 10 A5 5 0 0 1 5 10"/>
<path d="M20 10 A20 20 0 0 1 60 10"/><path d="M25 10 A15 15 0 0 1 55 10"/>
<path d="M30 10 A10 10 0 0 1 50 10"/><path d="M35 10 A5 5 0 0 1 45 10"/>
</g></pattern>'''

SEIGAIHA_LIGHT = f'''<pattern id="sgl" width="40" height="20" patternUnits="userSpaceOnUse">
<g fill="none" stroke="{PAPER}" stroke-width="1.1" opacity=".2">
<path d="M0 20 A20 20 0 0 1 40 20"/><path d="M5 20 A15 15 0 0 1 35 20"/>
<path d="M10 20 A10 10 0 0 1 30 20"/><path d="M15 20 A5 5 0 0 1 25 20"/>
<path d="M-20 10 A20 20 0 0 1 20 10"/><path d="M-15 10 A15 15 0 0 1 15 10"/>
<path d="M-10 10 A10 10 0 0 1 10 10"/><path d="M-5 10 A5 5 0 0 1 5 10"/>
<path d="M20 10 A20 20 0 0 1 60 10"/><path d="M25 10 A15 15 0 0 1 55 10"/>
<path d="M30 10 A10 10 0 0 1 50 10"/><path d="M35 10 A5 5 0 0 1 45 10"/>
</g></pattern>'''

DEFS = f"{HALFTONE}\n{WASHI}\n{SEIGAIHA}"
DEFS_LIGHT = f"{HALFTONE}\n{WASHI}\n{SEIGAIHA_LIGHT}"


def sh(*args):
    return subprocess.check_output(args, text=True)


def gh_json(*args):
    return json.loads(sh("gh", "api", *args))


# ---------------------------------------------------------------- live data
repos = json.loads(sh("gh", "repo", "list", U, "--limit", "300", "--json",
                      "name,isFork,stargazerCount"))
own = [r for r in repos if not r["isFork"]]
langs = {}
for r in own:
    try:
        for k, v in gh_json(f"repos/{U}/{r['name']}/languages").items():
            langs[k] = langs.get(k, 0) + v
    except Exception:
        pass
lang_total = sum(langs.values()) or 1
top_langs = sorted(langs.items(), key=lambda x: -x[1])[:5]
stars = sum(r["stargazerCount"] for r in own)
n_repos = len(own)
n_blades = len(langs)

q = ('{user(login:"%s"){createdAt followers{totalCount} contributionsCollection{'
     'totalCommitContributions restrictedContributionsCount totalPullRequestContributions '
     'totalRepositoriesWithContributedCommits contributionCalendar{totalContributions '
     'weeks{contributionDays{contributionCount date weekday}}}}}}') % U
u = json.loads(sh("gh", "api", "graphql", "-f", "query=" + q))["data"]["user"]
cc = u["contributionsCollection"]
cal = cc["contributionCalendar"]
days = [d for w in cal["weeks"] for d in w["contributionDays"]]
cur = best = run = 0
for d in days:
    run = run + 1 if d["contributionCount"] > 0 else 0
    best = max(best, run)
for d in reversed(days):
    if d["contributionCount"] > 0:
        cur += 1
    elif d is days[-1]:
        continue
    else:
        break
active = sum(1 for d in days if d["contributionCount"] > 0)
peak = max(days, key=lambda d: d["contributionCount"])
wd = [0] * 7
for d in days:
    wd[d["weekday"]] += d["contributionCount"]
bestday = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"][wd.index(max(wd))]
total_contrib = cal["totalContributions"]
total_commits = cc["totalCommitContributions"] + cc["restrictedContributionsCount"]
prs = cc["totalPullRequestContributions"]
repos_touched = cc["totalRepositoriesWithContributedCommits"]
followers = u["followers"]["totalCount"]
since = u["createdAt"][:7]
updated = datetime.date.today().isoformat()

w = json.loads(sh("gh", "repo", "view", f"{U}/wiwia", "--json",
                  "stargazerCount,forkCount,languages"))
link = sh("gh", "api", "-i", f"repos/{U}/wiwia/commits?per_page=1")
wcommits = int(link.split("page=")[-1].split(">")[0]) if 'rel="last"' in link else 1
wl = sorted(((l["node"]["name"], l["size"]) for l in w["languages"]), key=lambda x: -x[1])
wt = sum(s for _, s in wl) or 1

# wiwia constants (truth: wiwi/config.py PROVIDER_TYPES, 3 wire dialects, 2 backends)
W_PROVIDERS, W_DIALECTS, W_BACKENDS = 11, 3, 2
W_PAIRINGS = W_PROVIDERS * W_DIALECTS

SHORT = {"TypeScript": "TS", "Python": "PYTHON", "Go": "GO", "Rust": "RUST",
         "JavaScript": "JS", "HTML": "HTML", "CSS": "CSS", "SCSS": "SCSS",
         "Shell": "SHELL", "PowerShell": "PS", "Dockerfile": "DOCKER",
         "Makefile": "MAKE"}
STACK_LINE = " · ".join(SHORT.get(k, k.upper()) for k, _ in top_langs[:4])


def petals(rng, n, w, h, dur=(9, 16)):
    out = []
    for _ in range(n):
        x = rng.uniform(0, w)
        sz = rng.uniform(8, 16)
        d = rng.uniform(*dur)
        dl = -rng.uniform(0, d)
        dx = rng.uniform(-160, -60)
        op = rng.uniform(.35, .85)
        out.append(
            f'<g style="animation:fall {d:.1f}s linear {dl:.1f}s infinite;'
            f'--dx:{dx:.0f}px;--h:{h + 40}px">'
            f'<use href="#petal" x="{x:.0f}" y="-30" width="{sz:.0f}" height="{sz:.0f}" '
            f'opacity="{op:.2f}" style="transform-box:fill-box;transform-origin:center;'
            f'animation:twirl {d / 3:.1f}s linear infinite"/></g>')
    return "".join(out)


def rays(rng, cx, cy, n, r1, r2):
    out = []
    for i in range(n):
        a = i / n * 2 * math.pi
        w = rng.uniform(1, 5)
        out.append(f'<line x1="{cx + math.cos(a) * r1:.0f}" y1="{cy + math.sin(a) * r1:.0f}" '
                   f'x2="{cx + math.cos(a) * r2:.0f}" y2="{cy + math.sin(a) * r2:.0f}" '
                   f'stroke="{INK}" stroke-width="{w:.1f}"/>')
    return "".join(out)


# ================================================================ 1. HERO
rng = random.Random(11)
W, H = 1200, 560
hero = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{DEFS}
<clipPath id="c"><rect x="6" y="6" width="{W - 12}" height="{H - 12}"/></clipPath>
<radialGradient id="sun" cx=".45" cy=".4"><stop offset="0" stop-color="#ff7b7f"/><stop offset=".7" stop-color="{RED}"/><stop offset="1" stop-color="#b51d2a"/></radialGradient>
<linearGradient id="fog" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PAPER}" stop-opacity="0"/><stop offset="1" stop-color="{PAPER}"/></linearGradient>
</defs>
<style>
@keyframes fall{{from{{transform:translate(0,0)}}to{{transform:translate(var(--dx),var(--h))}}}}
@keyframes twirl{{to{{transform:rotate(360deg)}}}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes ink{{from{{stroke-dashoffset:var(--l)}}to{{stroke-dashoffset:0}}}}
@keyframes cut{{0%,68%{{transform:translateX(-1500px)}}76%,100%{{transform:translateX(1500px)}}}}
@keyframes flash{{0%,70%,100%{{opacity:0}}73%{{opacity:.32}}}}
@keyframes split{{0%,72%{{transform:none}}75%{{transform:translate(7px,-5px)}}82%,100%{{transform:none}}}}
@keyframes stamp{{0%{{opacity:0;transform:scale(3) rotate(-30deg)}}60%{{opacity:1;transform:scale(.9) rotate(-8deg)}}100%{{opacity:1;transform:scale(1) rotate(-8deg)}}}}
@keyframes type{{from{{width:0}}}}
@keyframes blink{{50%{{opacity:0}}}}
@keyframes breathe{{0%,100%{{transform:scale(1)}}50%{{transform:scale(1.035)}}}}
.brush{{font:900 150px {BR};fill:{INK}}}
{REDUCED}
</style>
<rect width="{W}" height="{H}" fill="{PAPER}"/>
<rect width="{W}" height="{H}" fill="{PAPER}" filter="url(#paper)"/>
<rect width="{W}" height="{H}" fill="url(#wf)" opacity=".9"/>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="url(#ht)" opacity=".7"/>
<g opacity=".26" style="transform-origin:870px 260px;animation:spin 140s linear infinite">{rays(rng, 870, 260, 96, 200, 1000)}</g>
<g style="transform-origin:870px 260px;animation:breathe 6s ease-in-out infinite"><circle cx="870" cy="260" r="185" fill="url(#sun)" filter="url(#glow)"/><circle cx="870" cy="260" r="185" fill="url(#ht)"/></g>
<circle cx="870" cy="260" r="205" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="4 10" style="transform-origin:870px 260px;animation:spin 40s linear infinite reverse"/>
<circle cx="870" cy="260" r="197" fill="none" stroke="{GOLD}" stroke-width="1.5" stroke-dasharray="2 16" opacity=".7" style="transform-origin:870px 260px;animation:spin 90s linear infinite"/>
<!-- distant mountains + torii -->
<path d="M560 470 L680 380 L740 420 L840 330 L930 410 L1010 360 L1200 470Z" fill="{INK}" opacity=".18"/>
<path d="M460 520 L620 430 L700 470 L820 400 L960 480 L1080 420 L1200 520Z" fill="{INK}" opacity=".3"/>
<g fill="{INK}" opacity=".26">
<path d="M615 352 Q665 338 715 352 L715 362 Q665 348 615 362Z"/>
<rect x="630" y="372" width="70" height="7"/>
<rect x="638" y="362" width="9" height="108"/>
<rect x="683" y="362" width="9" height="108"/>
<rect x="650" y="392" width="30" height="6"/>
</g>
<!-- cranes -->
<g stroke="{INK}" stroke-width="2.2" fill="none" opacity=".55" stroke-linecap="round">
<path d="M600 236 q10 -10 20 0 q10 -10 20 0"/><path d="M646 214 q7 -7 14 0 q7 -7 14 0"/>
<path d="M676 250 q6 -6 12 0 q6 -6 12 0"/>
</g>
<!-- ronin -->
<g style="animation:split 5s ease-in-out infinite" fill="{INK}">
<path d="M808 500 L820 345 Q798 315 823 283 Q813 255 838 237 Q868 220 893 240 Q913 260 903 287 Q933 315 913 350 L933 500Z"/>
<path d="M776 243 Q868 186 960 243 L950 252 Q868 214 786 252Z"/>
<path d="M913 315 L1072 160 L1078 166 L923 327Z"/>
<rect x="1066" y="152" width="18" height="6" transform="rotate(-44 1075 155)"/>
<path d="M826 300 Q760 360 790 430 L800 425 Q780 370 836 315Z" opacity=".85"/>
<path d="M813 352 Q865 366 915 350 L917 361 Q865 377 811 363Z" fill="{RED}" opacity=".9"/>
</g>
<rect x="0" y="440" width="{W}" height="120" fill="url(#fog)"/>
<rect x="0" y="496" width="{W}" height="54" fill="url(#sg)" opacity=".28"/>
<!-- cherry branch -->
<g stroke="{INK}" stroke-width="4" fill="none" stroke-linecap="round">
<path d="M1205 2 Q1142 40 1082 58 Q1038 72 1002 92"/>
<path d="M1122 44 Q1102 70 1072 84"/><path d="M1152 30 Q1162 58 1182 78"/>
</g>
<use href="#blossom" x="1064" y="42" width="38" height="38"/>
<use href="#blossom" x="1016" y="74" width="30" height="30"/>
<use href="#blossom" x="1098" y="60" width="28" height="28"/>
<use href="#blossom" x="1150" y="18" width="34" height="34"/>
<use href="#blossom" x="1180" y="72" width="26" height="26"/>
{petals(rng, 28, W + 200, H)}
<!-- slash -->
<rect width="{W}" height="{H}" fill="#fff" style="animation:flash 5s infinite"/>
<g style="animation:cut 5s cubic-bezier(.8,0,.2,1) infinite"><path d="M-200 560 L1400 -40 L1400 -28 L-200 572Z" fill="#fff"/><path d="M-200 566 L1400 -34" stroke="{RED}" stroke-width="2"/></g>
<!-- title -->
<text x="60" y="185" class="brush" style="paint-order:stroke;stroke:{PAPER};stroke-width:12;animation:fade .7s both">新免</text>
<text x="60" y="345" class="brush" style="paint-order:stroke;stroke:{PAPER};stroke-width:12;fill:{RED};animation:fade .7s .2s both">武蔵</text>
<path d="M58 372 Q300 352 590 368" stroke="{INK}" stroke-width="16" fill="none" stroke-linecap="round" filter="url(#brush)" stroke-dasharray="620" style="--l:620;animation:ink 1s .5s ease-out both"/>
<rect x="60" y="392" width="530" height="62" fill="{INK}" style="animation:fade .6s .7s both"/>
<rect x="60" y="392" width="6" height="62" fill="{RED}" style="animation:fade .6s .7s both"/>
<text x="82" y="439" style="font:900 46px {IM};letter-spacing:7px;fill:{PAPER};animation:fade .6s .8s both">SHINMEN TAKEZO</text>
<svg x="62" y="470" width="620" height="30" style="animation:type 2.2s 1.1s steps(44) both"><text y="22" style="font:700 18px {MO};letter-spacing:3px;fill:{INK}">// FULL STACK · BACKEND · AI / LLM ENGINEER</text></svg>
<rect x="62" y="506" width="12" height="4" fill="{RED}" style="animation:blink 1s step-end infinite"/>
<text x="84" y="512" style="font:700 12px {MO};letter-spacing:4px;fill:{RED}">EP.01 — 剣禅一如 · THE WAY OF THE CODE</text>
<text x="62" y="536" style="font:700 11px {MO};letter-spacing:2px;fill:{INK};opacity:.6">// github.com/shinmentakezo07 · builder of wiwia</text>
<!-- seal -->
<g transform="translate(1100 470)"><g style="animation:stamp .7s 1.2s cubic-bezier(.3,1.6,.5,1) both">
<rect x="-52" y="-52" width="104" height="104" rx="10" fill="{PAPER}" fill-opacity=".6" stroke="{RED}" stroke-width="7" filter="url(#rough)"/>
<rect x="-44" y="-44" width="88" height="88" rx="6" fill="none" stroke="{GOLD}" stroke-width="1.5" opacity=".7"/>
<text y="-6" text-anchor="middle" style="font:900 40px {BR};fill:{RED}">二天</text><text y="36" text-anchor="middle" style="font:900 40px {BR};fill:{RED}">一流</text></g></g>
<text x="620" y="110" transform="rotate(-12 620 110)" style="font:900 italic 56px {IM};fill:{INK};paint-order:stroke;stroke:{PAPER};stroke-width:6">ZAN!!</text>
<text x="1168" y="170" writing-mode="tb" style="font:900 26px {BR};fill:{INK};letter-spacing:6px">剣禅一如</text>
</g>
<rect x="6" y="6" width="{W - 12}" height="{H - 12}" fill="none" stroke="{INK}" stroke-width="7" filter="url(#rough)"/>
</svg>'''
open(os.path.join(ASSETS, "hero.svg"), "w").write(hero)

# ======================================================== 2. CHARACTER SHEET
W, H = 1200, 380
bars = ""
for i, (k, v) in enumerate(top_langs):
    pct = v / lang_total
    y = 112 + i * 46
    lv = max(1, round(pct * 100))
    cy = y + 17
    bw = max(6.0, 500 * pct)
    tip = min(14.0, bw * 0.45)
    body = max(0.0, bw - tip)
    bx = 592
    blade = (f"M{bx} {cy - 8} H{bx + body:.1f} L{bx + bw:.1f} {cy} "
             f"L{bx + body:.1f} {cy + 8} H{bx} Z")
    shine = f"M{bx + 3} {cy - 4} H{bx + body:.1f}"
    bars += f'''<g><g style="animation:fade .5s {0.25 + i * 0.15:.2f}s both">
<text x="560" y="{y}" class="lbl">{k.upper()}</text>
<text x="1140" y="{y}" class="lbl" text-anchor="end">LV.{lv:02d}</text>
<path d="M{bx} {cy} H{bx + 500}" stroke="{INK}" stroke-width="1.5" stroke-dasharray="3 6" opacity=".18"/>
<rect x="560" y="{cy - 11}" width="24" height="22" fill="{INK}"/>
<path d="M565 {cy} l4 -4 l4 4 l-4 4Z" fill="{RED}"/><path d="M575 {cy} l4 -4 l4 4 l-4 4Z" fill="{RED}"/>
<rect x="585" y="{cy - 14}" width="5" height="28" fill="{GOLD}" stroke="{INK}" stroke-width="1.5"/>
<g style="transform-origin:{bx}px {cy}px;animation:grow 1.2s {0.45 + i * 0.15:.2f}s cubic-bezier(.2,.9,.2,1) both">
<path d="{blade}" fill="{RED if i == 0 else INK}"/>
<path d="{shine}" stroke="{PAPER}" stroke-width="1.5" opacity=".35"/>
</g>
</g></g>'''


def sheet_stat(x, n, label):
    return f'''<g transform="translate({x} 276)"><g style="animation:fade .5s both">
<rect width="146" height="84" fill="{INK}"/>
<path d="M0 0 L18 0 L0 18Z" fill="{RED}"/>
<rect x="6" y="6" width="134" height="72" fill="none" stroke="{GOLD}" stroke-width="1" opacity=".45"/>
<text x="73" y="52" text-anchor="middle" style="font:900 42px {IM};fill:{PAPER}">{n}</text>
<text x="73" y="72" text-anchor="middle" class="lbl" style="fill:{GOLD};font-size:11px">{label}</text>
</g></g>'''


sheet = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{DEFS}</defs>
<style>
@keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes blink{{50%{{opacity:0}}}}
.lbl{{font:800 15px {MO};letter-spacing:2.5px;fill:{INK}}}
.h{{font:900 30px {IM};letter-spacing:4px;fill:{INK}}}
{REDUCED}
</style>
<rect width="{W}" height="{H}" fill="{PAPER}"/>
<rect width="{W}" height="{H}" fill="{PAPER}" filter="url(#paper)"/>
<rect width="{W}" height="{H}" fill="url(#wf)" opacity=".9"/>
<rect width="{W}" height="{H}" fill="url(#sg)" opacity=".16"/>
<rect x="6" y="6" width="500" height="{H - 12}" fill="url(#ht)" opacity=".4"/>
<rect x="6" y="6" width="500" height="{H - 12}" fill="url(#sg)" opacity=".3"/>
<text x="40" y="64" class="h">参 · CHARACTER SHEET</text>
<rect x="40" y="76" width="64" height="5" fill="{RED}"/>
<text x="40" y="112" class="lbl">ROLE ....... FULL STACK DEVELOPER</text>
<text x="40" y="138" class="lbl">CORE ....... BACKEND ENGINEER</text>
<text x="40" y="164" class="lbl">PATH ....... AI / LLM ENGINEER</text>
<text x="40" y="190" class="lbl">STACK ...... {STACK_LINE}</text>
<text x="40" y="216" class="lbl">STATUS ..... <tspan fill="{RED}">● TRAINING</tspan><tspan style="animation:blink 1s step-end infinite">_</tspan></text>
<text x="40" y="242" class="lbl">SINCE ...... OCT 2025</text>
{sheet_stat(40, n_repos, "REPOS")}{sheet_stat(196, stars, "STARS")}{sheet_stat(352, n_blades, "BLADES")}
<line x1="520" y1="20" x2="520" y2="{H - 20}" stroke="{INK}" stroke-width="7"/>
<text x="560" y="64" class="h">技 · <tspan fill="{RED}">MASTERY</tspan></text>
<text x="1140" y="64" text-anchor="end" class="lbl" style="font-size:11px;fill:{RED}">TOP 5 · BY BYTES</text>
{bars}
<g transform="translate(1104 316)"><rect width="42" height="42" fill="none" stroke="{RED}" stroke-width="4" filter="url(#rough)"/><text x="21" y="32" text-anchor="middle" style="font:900 28px {BR};fill:{RED}">武</text></g>
<text x="560" y="354" class="lbl" style="font-size:11px;opacity:.55">MEASURED ACROSS {n_repos} OWNED REPOS · UPDATED {updated}</text>
<rect x="6" y="6" width="{W - 12}" height="{H - 12}" fill="none" stroke="{INK}" stroke-width="7" filter="url(#rough)"/>
</svg>'''
open(os.path.join(ASSETS, "sheet.svg"), "w").write(sheet)

# ========================================================= 3. WIWIA SHOWCASE
rng = random.Random(17)
W, H = 1200, 560
PAL = {"Python": "#3776AB", "Rust": "#ce422b", "TypeScript": "#3178C6",
       "CSS": "#c1121f", "Shell": "#4EAA25", "HTML": "#e34c26",
       "Dockerfile": "#384d54", "JavaScript": "#d4a017"}
seg = ""
leg = ""
x = 643.0
for i, (n, s) in enumerate(wl[:5]):
    ww = 494 * s / wt
    seg += (f'<rect x="{x:.1f}" y="419" width="{ww:.1f}" height="16" fill="{PAL.get(n, INK)}" '
            f'style="transform-origin:643px 0;animation:grow 1.4s .4s cubic-bezier(.2,.9,.2,1) both"/>')
    x += ww
    leg += (f'<g transform="translate({640 + (i % 3) * 170} {462 + (i // 3) * 24})">'
            f'<rect width="12" height="12" fill="{PAL.get(n, INK)}"/>'
            f'<text x="20" y="11" class="m">{n} {100 * s / wt:.1f}%</text></g>')
flow_in = ["OpenAI Chat", "OpenAI Responses", "Anthropic Messages"]
flow_out = ["OpenAI", "Anthropic", "Gemini", "OpenRouter", "NVIDIA NIM", "OpenCode Zen"]
fin = "".join(
    f'<g style="animation:fade .5s {0.2 + i * .15:.2f}s both">'
    f'<rect x="640" y="{112 + i * 44}" width="170" height="32" fill="{INK}"/>'
    f'<text x="725" y="{133 + i * 44}" text-anchor="middle" class="m" style="fill:{PAPER}">{t}</text>'
    f'<path d="M810 {128 + i * 44} L900 196" stroke="{RED}" stroke-width="2" stroke-dasharray="6 5" style="animation:flow 1s linear infinite"/></g>'
    for i, t in enumerate(flow_in))
fout = "".join(
    f'<g style="animation:fade .5s {0.8 + i * .12:.2f}s both">'
    f'<path d="M982 196 L1030 {116 + i * 30}" stroke="{INK}" stroke-width="2" stroke-dasharray="6 5" style="animation:flow 1s linear infinite"/>'
    f'<rect x="1030" y="{104 + i * 30}" width="130" height="24" fill="none" stroke="{INK}" stroke-width="3"/>'
    f'<text x="1095" y="{121 + i * 30}" text-anchor="middle" class="m" style="font-size:11px">{t}</text></g>'
    for i, t in enumerate(flow_out))


def wbox(x, y, n, label):
    return (f'<g transform="translate({x} {y})"><g style="animation:fade .5s both">'
            f'<rect width="128" height="84" fill="{INK}"/>'
            f'<path d="M0 0 L14 0 L0 14Z" fill="{RED}"/>'
            f'<rect x="6" y="6" width="116" height="72" fill="none" stroke="{GOLD}" stroke-width="1" opacity=".45"/>'
            f'<text x="64" y="50" text-anchor="middle" style="font:900 38px {IM};fill:{PAPER}">{n}</text>'
            f'<text x="64" y="71" text-anchor="middle" class="m" style="fill:{GOLD};font-size:10px">{label}</text>'
            f'</g></g>')


wiwia = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{DEFS}</defs>
<style>
@keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes flow{{to{{stroke-dashoffset:-22}}}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
@keyframes pulse{{0%,100%{{opacity:.85}}50%{{opacity:1}}}}
@keyframes fall{{from{{transform:translate(0,0)}}to{{transform:translate(var(--dx),var(--h))}}}}
@keyframes twirl{{to{{transform:rotate(360deg)}}}}
.m{{font:700 13px {MO};fill:{INK};letter-spacing:1px}}
.h{{font:900 30px {IM};letter-spacing:4px;fill:{INK}}}
{REDUCED}
</style>
<rect width="{W}" height="{H}" fill="{PAPER}"/>
<rect width="{W}" height="{H}" fill="{PAPER}" filter="url(#paper)"/>
<rect width="{W}" height="{H}" fill="url(#wf)" opacity=".9"/>
<rect width="{W}" height="{H}" fill="url(#sg)" opacity=".16"/>
<rect x="6" y="6" width="590" height="{H - 12}" fill="url(#ht)" opacity=".4"/>
<rect x="6" y="6" width="590" height="{H - 12}" fill="url(#sg)" opacity=".3"/>
<text x="40" y="150" style="font:900 140px {BR};fill:{RED}">渦</text>
<text x="200" y="108" style="font:900 72px {IM};letter-spacing:8px;fill:{INK}">WIWIA</text>
<path d="M200 122 Q320 110 442 120" stroke="{RED}" stroke-width="8" fill="none" stroke-linecap="round" filter="url(#brush)" opacity=".9"/>
<text x="200" y="146" class="m" style="font-size:14px">ONE GATEWAY · EVERY DIALECT</text>
<text x="200" y="168" class="m" style="font-size:14px">ANY PROVIDER BEHIND IT</text>
<rect x="200" y="182" width="168" height="20" fill="{INK}"/>
<text x="284" y="196" text-anchor="middle" class="m" style="font-size:10px;fill:{GOLD};letter-spacing:2px">OPEN SOURCE · MIT</text>
<text x="40" y="224" class="m"><tspan fill="{RED}">›</tspan> No pairwise converters — one canonical IR</text>
<text x="40" y="249" class="m"><tspan fill="{RED}">›</tspan> Two backends, one contract: Python/FastAPI + Rust/Axum</text>
<text x="40" y="274" class="m"><tspan fill="{RED}">›</tspan> React 19 console · SQLite / Postgres state</text>
<text x="40" y="299" class="m"><tspan fill="{RED}">›</tspan> Point Claude Code or Codex CLI at any model</text>
<text x="40" y="324" class="m"><tspan fill="{RED}">›</tspan> Streaming journal · retries · fallbacks · budgets</text>
<text x="592" y="396" writing-mode="tb" style="font:900 16px {BR};fill:{INK};opacity:.55;letter-spacing:3px">一所懸命</text>
{wbox(40, 348, W_DIALECTS, "DIALECTS IN")}{wbox(178, 348, W_PROVIDERS, "PROVIDERS")}{wbox(316, 348, W_PAIRINGS, "PAIRINGS")}{wbox(454, 348, W_BACKENDS, "BACKENDS")}
{wbox(40, 448, wcommits, "COMMITS")}{wbox(178, 448, w["stargazerCount"], "STARS")}{wbox(316, 448, w["forkCount"], "FORKS")}{wbox(454, 448, len(wl), "LANGUAGES")}
<line x1="610" y1="20" x2="610" y2="{H - 20}" stroke="{INK}" stroke-width="7"/>
<text x="640" y="64" class="h">流 · <tspan fill="{RED}">REQUEST FLOW</tspan></text>
<text x="1160" y="64" text-anchor="end" class="m" style="font-size:10px;fill:{RED}">ONE CANONICAL IR</text>
<text x="640" y="102" class="m" style="font-size:10px;fill:{RED};letter-spacing:3px">IN</text>
<text x="1030" y="94" class="m" style="font-size:10px;fill:{RED};letter-spacing:3px">OUT</text>
{fin}
<g transform="translate(940 196)"><circle r="46" fill="{RED}"/><g style="animation:spin 6s linear infinite"><circle r="58" fill="none" stroke="{INK}" stroke-width="3" stroke-dasharray="10 8"/></g><g style="animation:spin 16s linear infinite reverse"><circle r="51" fill="none" stroke="{GOLD}" stroke-width="1.5" stroke-dasharray="2 10" opacity=".8"/></g><text y="7" text-anchor="middle" style="font:900 20px {IM};fill:{PAPER};letter-spacing:2px">IR</text></g>
<text x="940" y="274" text-anchor="middle" class="m" style="font-size:9px;letter-spacing:2px;opacity:.7">CANONICAL IR</text>
{fout}
<text x="640" y="320" class="m" style="font-size:10px;opacity:.7">+5 MORE — GMI CLOUD · B.AI · HERMES · IFM · ANY OPENAI-COMPATIBLE</text>
<text x="640" y="400" class="h" style="font-size:22px">技 · CODEBASE</text>
<text x="1160" y="400" text-anchor="end" class="m" style="font-size:10px;fill:{RED}">{len(wl)} LANGUAGES · {wt / 1e6:.1f} MB</text>
<rect x="640" y="416" width="500" height="22" fill="none" stroke="{INK}" stroke-width="3"/>
{seg}{leg}
<a href="https://github.com/{U}/wiwia"><rect x="960" y="510" width="180" height="34" fill="{RED}" style="animation:pulse 2s infinite"/><rect x="965" y="515" width="170" height="24" fill="none" stroke="{GOLD}" stroke-width="1" opacity=".6"/><text x="1050" y="533" text-anchor="middle" style="font:900 17px {IM};fill:{PAPER};letter-spacing:3px">VIEW REPO →</text></a>
<text x="640" y="532" class="m" style="font-size:10px;opacity:.55">MIT LICENSED · OPEN SOURCE</text>
{petals(rng, 7, 1200, 560, (10, 16))}
<rect x="6" y="6" width="{W - 12}" height="{H - 12}" fill="none" stroke="{INK}" stroke-width="7" filter="url(#rough)"/>
</svg>'''
open(os.path.join(ASSETS, "wiwia.svg"), "w").write(wiwia)

# ============================================================ 4. BATTLE LOG
rng = random.Random(29)
W, H = 1200, 400
weeks = cal["weeks"][-52:]
mx = max(d["contributionCount"] for d in days) or 1
x0, y0, pitch, row_h, cell = 48, 204, 21, 21, 18
cells = ""
for i, wk in enumerate(weeks):
    for d in wk["contributionDays"]:
        c = d["contributionCount"]
        if c == 0:
            fill, op = INK, ".07"
        else:
            r = c / mx
            fill = RED if r > .5 else INK
            op = f"{.32 + .68 * min(1, r * 2):.2f}"
        cells += (f'<rect x="{x0 + i * pitch:.1f}" y="{y0 + d["weekday"] * row_h}" '
                  f'width="{cell}" height="{cell}" fill="{fill}" opacity="{op}" '
                  f'style="animation:pop .3s {i * 0.02:.2f}s both"/>')
month_labels = ""
seen = set()
for i, wk in enumerate(weeks):
    for d in wk["contributionDays"]:
        if d["date"][8:10] == "01":
            m = datetime.date.fromisoformat(d["date"]).strftime("%b").upper()
            if (i, m) not in seen:
                seen.add((i, m))
                month_labels += f'<text x="{x0 + i * pitch}" y="196" class="m" style="font-size:9px;opacity:.55">{m}</text>'
day_labels = "".join(
    f'<text x="40" y="{y0 + row * row_h + 13}" text-anchor="end" class="m" style="font-size:8px;opacity:.5">{name}</text>'
    for row, name in [(1, "MON"), (3, "WED"), (5, "FRI")])

stat_data = [
    (40, total_contrib, "CONTRIBUTIONS"),
    (205, total_commits, "COMMITS"),
    (370, cur, "DAY STREAK"),
    (535, best, "BEST STREAK"),
    (700, active, "ACTIVE DAYS"),
    (865, peak["contributionCount"], "PEAK " + peak["date"][5:]),
    (1030, prs, "PRS"),
]
stats = "".join(
    f'<g transform="translate({x} 100)"><g style="animation:fade .5s both">'
    f'<rect x="-10" y="-38" width="3" height="46" fill="{RED}" opacity=".8"/>'
    f'<text style="font:900 46px {IM};fill:{INK}">{n}</text>'
    f'<text y="24" class="m" style="fill:{RED};font-size:10px">{label}</text></g></g>'
    for x, n, label in stat_data)

legend_sq = "".join(
    f'<rect x="{1004 + i * 17}" y="371" width="12" height="12" fill="{RED if i == 4 else INK}" '
    f'opacity="{op}"/>'
    for i, op in enumerate([".07", ".3", ".5", ".7", "1"]))

log = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{DEFS}</defs>
<style>
@keyframes pop{{from{{opacity:0}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes fall{{from{{transform:translate(0,0)}}to{{transform:translate(var(--dx),var(--h))}}}}
@keyframes twirl{{to{{transform:rotate(360deg)}}}}
.m{{font:700 12px {MO};fill:{INK};letter-spacing:2px}}
{REDUCED}
</style>
<rect width="{W}" height="{H}" fill="{PAPER}"/>
<rect width="{W}" height="{H}" fill="{PAPER}" filter="url(#paper)"/>
<rect width="{W}" height="{H}" fill="url(#wf)" opacity=".9"/>
<rect width="{W}" height="{H}" fill="url(#sg)" opacity=".16"/>
<rect width="{W}" height="44" fill="{INK}"/>
<rect width="{W}" height="44" fill="url(#ht)" opacity=".3"/>
<g transform="translate(14 6)"><rect width="32" height="32" fill="{RED}" filter="url(#rough)"/><text x="16" y="24" text-anchor="middle" style="font:900 20px {BR};fill:{PAPER}">戦</text></g>
<text x="58" y="30" style="font:900 22px {IM};letter-spacing:6px;fill:{PAPER}">BATTLE LOG — LAST 365 DAYS</text>
<text x="1160" y="29" text-anchor="end" style="font:700 10px {MO};letter-spacing:3px;fill:{GOLD}">UPDATED {updated}</text>
{stats}
<text x="40" y="154" class="m" style="font-size:11px;letter-spacing:1.5px">STRONGEST DAY: <tspan fill="{RED}">{bestday}</tspan>   ·   ON THE ROAD SINCE {since}   ·   REPOS TOUCHED: {repos_touched}   ·   FOLLOWERS: {followers}</text>
<line x1="40" y1="172" x2="1160" y2="172" stroke="{INK}" stroke-width="3"/>
{month_labels}{day_labels}
{cells}
<text x="40" y="382" style="font:900 15px {BR};fill:{INK};opacity:.55;letter-spacing:3px">継続は力なり</text>
<text x="990" y="381" text-anchor="end" class="m" style="font-size:9px;opacity:.6">LESS</text>
{legend_sq}
<text x="1094" y="381" class="m" style="font-size:9px;opacity:.6">MORE</text>
{petals(rng, 6, 1200, 400, (11, 16))}
<rect x="6" y="6" width="{W - 12}" height="{H - 12}" fill="none" stroke="{INK}" stroke-width="7" filter="url(#rough)"/>
</svg>'''
open(os.path.join(ASSETS, "battlelog.svg"), "w").write(log)

# ================================================================ 5. HANKO
rng = random.Random(37)
stack = [("TS", "型"), ("PY", "蛇"), ("GO", "囲"), ("RS", "錆"),
         ("JS", "脚"), ("DK", "鯨"), ("LX", "企"), ("AI", "智")]
W, H = 1200, 200
seals = ""
for i, (en, jp) in enumerate(stack):
    x = 85 + i * 147
    rot = [-8, 4, -3, 7, -5, 6, -6, 5][i]
    seals += f'''<g transform="translate({x} 100)"><g style="animation:stamp .5s {0.12 * i:.2f}s cubic-bezier(.3,1.7,.5,1) both;--r:{rot}deg">
<circle r="62" fill="{INK}" opacity=".035"/>
<circle r="56" fill="{PAPER}" fill-opacity=".6"/>
<circle r="56" fill="none" stroke="{RED}" stroke-width="6" filter="url(#rough)"/>
<circle r="47" fill="none" stroke="{GOLD}" stroke-width="1.5" stroke-dasharray="2 5" opacity=".8"/>
<circle cx="0" cy="-56" r="2.2" fill="{GOLD}"/><circle cx="56" cy="0" r="2.2" fill="{GOLD}"/>
<circle cx="0" cy="56" r="2.2" fill="{GOLD}"/><circle cx="-56" cy="0" r="2.2" fill="{GOLD}"/>
<text y="8" text-anchor="middle" style="font:900 48px {BR};fill:{RED}">{jp}</text>
<text y="39" text-anchor="middle" style="font:800 13px {MO};fill:{RED};letter-spacing:2px">{en}</text>
</g></g>'''
hanko = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{DEFS}</defs>
<style>
@keyframes stamp{{0%{{opacity:0;transform:scale(2.4) rotate(-40deg)}}100%{{opacity:1;transform:scale(1) rotate(var(--r))}}}}
@keyframes fall{{from{{transform:translate(0,0)}}to{{transform:translate(var(--dx),var(--h))}}}}
@keyframes twirl{{to{{transform:rotate(360deg)}}}}
{REDUCED}
</style>
<rect width="{W}" height="{H}" fill="{PAPER}"/>
<rect width="{W}" height="{H}" fill="{PAPER}" filter="url(#paper)"/>
<rect width="{W}" height="{H}" fill="url(#wf)" opacity=".9"/>
<rect width="{W}" height="{H}" fill="url(#sg)" opacity=".28"/>
{seals}
{petals(rng, 5, 1200, 200, (7, 11))}
<rect x="6" y="6" width="{W - 12}" height="{H - 12}" fill="none" stroke="{INK}" stroke-width="7" filter="url(#rough)"/>
</svg>'''
open(os.path.join(ASSETS, "hanko.svg"), "w").write(hanko)

# ============================================================ SECTION HEADERS
for fn, jp, en, sub in [
    ("h1", "壱", "THE MAIN QUEST", "FLAGSHIP PROJECT · WIWIA"),
    ("h2", "弐", "WEAPONS OF CHOICE", "THE ARSENAL · TECH STACK"),
    ("h3", "参", "TRAINING RECORD", "LAST 365 DAYS OF STEEL"),
]:
    open(os.path.join(ASSETS, f"{fn}.svg"), "w").write(f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="110" viewBox="0 0 1200 110">
<defs>{DEFS_LIGHT}</defs>
<style>
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes ink{{from{{stroke-dashoffset:var(--l)}}to{{stroke-dashoffset:0}}}}
{REDUCED}
</style>
<path d="M14 20 L1186 12 L1180 98 L20 104Z" fill="{INK}" filter="url(#rough)"/>
<rect x="20" y="16" width="1160" height="84" fill="url(#sgl)" opacity=".22"/>
<rect x="20" y="16" width="1160" height="84" fill="url(#ht)" opacity=".25"/>
<circle cx="78" cy="58" r="34" fill="{RED}" filter="url(#rough)"/>
<circle cx="78" cy="58" r="27" fill="none" stroke="{GOLD}" stroke-width="1.5" stroke-dasharray="2 5" opacity=".8"/>
<text x="78" y="76" text-anchor="middle" style="font:900 50px {BR};fill:{PAPER}">{jp}</text>
<text x="136" y="66" style="font:900 40px {IM};letter-spacing:9px;fill:{PAPER};animation:fade .6s both">{en}</text>
<text x="138" y="88" style="font:700 11px {MO};letter-spacing:5px;fill:{GOLD}">— {sub}</text>
<path d="M720 56 H1110" stroke="{PAPER}" stroke-width="3" stroke-dasharray="400" style="--l:400;animation:ink 1.6s ease-out both"/>
<path d="M1110 56 l14 -9 l14 9 l-14 9Z" fill="{RED}"/><circle cx="1160" cy="56" r="5" fill="{GOLD}"/>
</svg>''')

# ================================================================ CONNECT
rng = random.Random(43)
links = [("GITHUB", "門", "@shinmentakezo07"),
         ("WIWIA", "渦", "ONE GATEWAY · ANY MODEL"),
         ("CONTACT", "文", "OPEN TO COLLABS")]
cards = "".join(
    f'<g transform="translate({60 + i * 390} 66)"><g style="animation:fade .5s {i * .15:.2f}s both">'
    f'<rect width="300" height="92" fill="{INK}"/>'
    f'<path d="M0 0 L18 0 L0 18Z" fill="{RED}"/>'
    f'<rect x="6" y="6" width="288" height="80" fill="none" stroke="{GOLD}" stroke-width="1.5" opacity=".85"/>'
    f'<text x="48" y="60" text-anchor="middle" style="font:900 38px {BR};fill:{RED}">{k}</text>'
    f'<text x="90" y="46" style="font:900 26px {IM};letter-spacing:4px;fill:{PAPER}">{n}</text>'
    f'<text x="90" y="68" style="font:700 10px {MO};letter-spacing:1px;fill:{GOLD}">{sub}</text>'
    f'<path d="M262 48 h18 m-6 -6 l6 6 l-6 6" stroke="{RED}" stroke-width="2.5" fill="none"/>'
    f'</g></g>'
    for i, (n, k, sub) in enumerate(links))
connect = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="220" viewBox="0 0 1200 220">
<defs>{DEFS}</defs>
<style>
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes fall{{from{{transform:translate(0,0)}}to{{transform:translate(var(--dx),var(--h))}}}}
@keyframes twirl{{to{{transform:rotate(360deg)}}}}
{REDUCED}
</style>
<rect width="1200" height="220" fill="{PAPER}"/>
<rect width="1200" height="220" fill="{PAPER}" filter="url(#paper)"/>
<rect width="1200" height="220" fill="url(#wf)" opacity=".9"/>
<rect width="1200" height="220" fill="url(#sg)" opacity=".24"/>
<text x="36" y="76" writing-mode="tb" style="font:900 18px {BR};fill:{INK};opacity:.5;letter-spacing:4px">縁結び</text>
<text x="1168" y="76" writing-mode="tb" style="font:900 18px {BR};fill:{INK};opacity:.5;letter-spacing:4px">武士道</text>
<text x="600" y="42" text-anchor="middle" style="font:900 26px {IM};letter-spacing:8px;fill:{INK}">縁 · <tspan fill="{RED}">CROSS BLADES WITH ME</tspan></text>
<line x1="120" y1="34" x2="360" y2="34" stroke="{RED}" stroke-width="2"/>
<line x1="840" y1="34" x2="1080" y2="34" stroke="{RED}" stroke-width="2"/>
{cards}
<text x="600" y="196" text-anchor="middle" style="font:700 12px {MO};letter-spacing:4px;fill:{INK};opacity:.7">一期一会 · OPEN TO COLLABS · LLM GATEWAYS · BACKEND SYSTEMS</text>
{petals(rng, 6, 1200, 220, (8, 12))}
<rect x="6" y="6" width="1188" height="208" fill="none" stroke="{INK}" stroke-width="7" filter="url(#rough)"/>
</svg>'''
open(os.path.join(ASSETS, "connect.svg"), "w").write(connect)

# ================================================================ FOOTER
rng = random.Random(31)
W, H = 1200, 200
waves = "".join(
    f'<path d="M{x} 200 q30 -40 60 0 q30 -40 60 0" fill="none" stroke="{PAPER}" stroke-width="2" opacity=".18"/>'
    for x in range(0, 2400, 120))
footer = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{DEFS_LIGHT}<clipPath id="fc"><rect width="{W}" height="{H}"/></clipPath></defs>
<style>
@keyframes fall{{from{{transform:translate(0,0)}}to{{transform:translate(var(--dx),var(--h))}}}}
@keyframes twirl{{to{{transform:rotate(360deg)}}}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
@keyframes drift{{to{{transform:translateX(-1200px)}}}}
@keyframes t{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
{REDUCED}
</style>
<g clip-path="url(#fc)">
<rect width="{W}" height="{H}" fill="{INK}"/>
<rect width="{W}" height="{H}" fill="url(#sgl)" opacity=".22"/>
<rect width="{W}" height="{H}" fill="url(#ht)" opacity=".45"/>
<g style="animation:drift 20s linear infinite" transform="translate(0 -20)">{waves}</g>
<g style="animation:drift 30s linear infinite" transform="translate(-60 -2)">{waves}</g>
<text x="24" y="42" writing-mode="tb" style="font:900 20px {BR};fill:{PAPER};opacity:.28;letter-spacing:5px">二天一流</text>
<text x="1166" y="42" writing-mode="tb" style="font:900 20px {BR};fill:{PAPER};opacity:.28;letter-spacing:5px">武士道</text>
<circle cx="110" cy="100" r="52" fill="none" stroke="{GOLD}" stroke-width="1.5" stroke-dasharray="2 7" opacity=".6"/>
<circle cx="110" cy="100" r="46" fill="{RED}" opacity=".95"/>
<text x="110" y="116" text-anchor="middle" style="font:900 42px {BR};fill:{PAPER}">武</text>
<circle cx="1090" cy="100" r="52" fill="none" stroke="{GOLD}" stroke-width="1.5" stroke-dasharray="2 7" opacity=".6"/>
<circle cx="1090" cy="100" r="46" fill="none" stroke="{RED}" stroke-width="4" stroke-dasharray="6 8" style="transform-origin:1090px 100px;animation:spin 20s linear infinite"/>
<text x="1090" y="114" text-anchor="middle" style="font:900 40px {BR};fill:{RED}">完</text>
<text x="600" y="82" text-anchor="middle" style="font:900 42px {BR};fill:{PAPER};letter-spacing:12px">千日の稽古を鍛とし</text>
<text x="600" y="120" text-anchor="middle" style="font:700 14px {MO};fill:{GOLD};letter-spacing:4px">"A THOUSAND DAYS OF PRACTICE TO FORGE — TEN THOUSAND TO POLISH."</text>
<text x="600" y="150" text-anchor="middle" style="font:700 12px {MO};fill:{RED};letter-spacing:5px;animation:t 2.5s infinite">— TO BE CONTINUED —</text>
<text x="600" y="180" text-anchor="middle" style="font:700 10px {MO};fill:{PAPER};letter-spacing:5px;opacity:.45">新免武蔵 · SHINMEN TAKEZO</text>
{petals(rng, 12, W + 200, H, (7, 12))}
</g>
</svg>'''
open(os.path.join(ASSETS, "footer.svg"), "w").write(footer)

print(f"built assets · repos={n_repos} stars={stars} blades={n_blades} "
      f"contribs={total_contrib} streak={cur}/{best} wiwia={wcommits} commits "
      f"langs={len(wl)} top={top_langs[0][0]} updated={updated}")
