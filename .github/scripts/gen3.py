# Visual upgrade pass: hero, headers, footer, connect banner + README.
# Reuses stats already baked into assets/*.svg (no API calls needed).
import random, math, re, os
random.seed(7)
U = "shinmentakezo07"
INK, PAPER, RED, GOLD = "#0b0b0d", "#f1e9d6", "#e63946", "#d4a017"
BR = "'Yuji Syuku','Shippori Mincho','Noto Serif JP',serif"
MO = "'JetBrains Mono','Fira Code',Consolas,monospace"
IM = "Impact,'Bebas Neue','Arial Black',sans-serif"
DEFS = f'''<pattern id="ht" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="4" cy="4" r="1.6" fill="{INK}" opacity=".18"/></pattern>
<filter id="rough"><feTurbulence type="fractalNoise" baseFrequency=".04" numOctaves="3" seed="4"/><feDisplacementMap in="SourceGraphic" scale="6"/></filter>
<filter id="brush"><feTurbulence type="fractalNoise" baseFrequency=".02 .3" numOctaves="2" seed="2"/><feDisplacementMap in="SourceGraphic" scale="9"/></filter>
<filter id="glow"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<symbol id="petal" viewBox="-10 -10 20 20"><path d="M0 -9 C7 -6 7 4 0 9 C-7 4 -7 -6 0 -9Z" fill="{RED}"/></symbol>'''

def petals(n, w, h, dur=(9, 16)):
    s = ""
    for _ in range(n):
        x = random.uniform(0, w); sz = random.uniform(8, 16); d = random.uniform(*dur); dl = -random.uniform(0, d)
        dx = random.uniform(-160, -60); op = random.uniform(.35, .85)
        s += (f'<g style="animation:fall {d:.1f}s linear {dl:.1f}s infinite;--dx:{dx:.0f}px;--h:{h+40}px">'
              f'<use href="#petal" x="{x:.0f}" y="-30" width="{sz:.0f}" height="{sz:.0f}" opacity="{op:.2f}" '
              f'style="transform-box:fill-box;transform-origin:center;animation:twirl {d/3:.1f}s linear infinite"/></g>')
    return s

KF = """@keyframes fall{from{transform:translate(0,0)}to{transform:translate(var(--dx),var(--h))}}
@keyframes twirl{to{transform:rotate(360deg)}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes fade{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
@keyframes ink{from{stroke-dashoffset:var(--l)}to{stroke-dashoffset:0}}
@keyframes cut{0%,68%{transform:translateX(-1500px)}76%,100%{transform:translateX(1500px)}}
@keyframes flash{0%,70%,100%{opacity:0}73%{opacity:.55}}
@keyframes split{0%,72%{transform:none}75%{transform:translate(7px,-5px)}82%,100%{transform:none}}
@keyframes stamp{0%{opacity:0;transform:scale(3) rotate(-30deg)}60%{opacity:1;transform:scale(.9) rotate(-8deg)}100%{opacity:1;transform:scale(1) rotate(-8deg)}}
@keyframes type{from{width:0}}
@keyframes blink{50%{opacity:0}}
@keyframes breathe{0%,100%{transform:scale(1)}50%{transform:scale(1.035)}}
@keyframes drift{to{transform:translateX(-1200px)}}"""

def rays(cx, cy, n, r1, r2):
    s = ""
    for i in range(n):
        a = i / n * 2 * math.pi; w = random.uniform(1, 5)
        s += f'<line x1="{cx+math.cos(a)*r1:.0f}" y1="{cy+math.sin(a)*r1:.0f}" x2="{cx+math.cos(a)*r2:.0f}" y2="{cy+math.sin(a)*r2:.0f}" stroke="{INK}" stroke-width="{w:.1f}"/>'
    return s

# ================= HERO =================
W, H = 1200, 560
hero = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{DEFS}
<clipPath id="c"><rect x="6" y="6" width="{W-12}" height="{H-12}"/></clipPath>
<radialGradient id="sun" cx=".45" cy=".4"><stop offset="0" stop-color="#ff7b7f"/><stop offset=".7" stop-color="{RED}"/><stop offset="1" stop-color="#b51d2a"/></radialGradient>
<linearGradient id="fog" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PAPER}" stop-opacity="0"/><stop offset="1" stop-color="{PAPER}"/></linearGradient>
</defs>
<style>{KF}
.brush{{font:900 150px {BR};fill:{INK}}}</style>
<rect width="{W}" height="{H}" fill="{PAPER}"/>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="url(#ht)" opacity=".7"/>
<g opacity=".28" style="transform-origin:870px 260px;animation:spin 140s linear infinite">{rays(870, 260, 96, 200, 1000)}</g>
<g style="transform-origin:870px 260px;animation:breathe 6s ease-in-out infinite"><circle cx="870" cy="260" r="185" fill="url(#sun)" filter="url(#glow)"/><circle cx="870" cy="260" r="185" fill="url(#ht)"/></g>
<circle cx="870" cy="260" r="205" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="4 10" style="transform-origin:870px 260px;animation:spin 40s linear infinite reverse"/>
<!-- distant mountains -->
<path d="M560 470 L680 380 L740 420 L840 330 L930 410 L1010 360 L1200 470Z" fill="{INK}" opacity=".18"/>
<path d="M460 520 L620 430 L700 470 L820 400 L960 480 L1080 420 L1200 520Z" fill="{INK}" opacity=".3"/>
<!-- ronin -->
<g style="animation:split 5s ease-in-out infinite" fill="{INK}">
<path d="M808 500 L820 345 Q798 315 823 283 Q813 255 838 237 Q868 220 893 240 Q913 260 903 287 Q933 315 913 350 L933 500Z"/>
<path d="M776 243 Q868 186 960 243 L950 252 Q868 214 786 252Z"/>
<path d="M913 315 L1072 160 L1078 166 L923 327Z"/>
<rect x="1066" y="152" width="18" height="6" transform="rotate(-44 1075 155)"/>
<path d="M826 300 Q760 360 790 430 L800 425 Q780 370 836 315Z" opacity=".85"/>
</g>
<rect x="0" y="440" width="{W}" height="120" fill="url(#fog)"/>
{petals(26, W+200, H)}
<!-- slash -->
<rect width="{W}" height="{H}" fill="#fff" style="animation:flash 5s infinite"/>
<g style="animation:cut 5s cubic-bezier(.8,0,.2,1) infinite"><path d="M-200 560 L1400 -40 L1400 -28 L-200 572Z" fill="#fff"/><path d="M-200 566 L1400 -34" stroke="{RED}" stroke-width="2"/></g>
<!-- title -->
<text x="60" y="185" class="brush" style="paint-order:stroke;stroke:{PAPER};stroke-width:12;animation:fade .7s both">新免</text>
<text x="60" y="345" class="brush" style="paint-order:stroke;stroke:{PAPER};stroke-width:12;fill:{RED};animation:fade .7s .2s both">武蔵</text>
<path d="M58 372 Q300 352 590 368" stroke="{INK}" stroke-width="16" fill="none" stroke-linecap="round" filter="url(#brush)" stroke-dasharray="620" style="--l:620;animation:ink 1s .5s ease-out both"/>
<rect x="60" y="392" width="530" height="62" fill="{INK}" style="animation:fade .6s .7s both"/>
<text x="78" y="439" style="font:900 46px {IM};letter-spacing:7px;fill:{PAPER};animation:fade .6s .8s both">SHINMEN TAKEZO</text>
<svg x="62" y="470" width="620" height="30" style="animation:type 2.2s 1.1s steps(44) both"><text y="22" style="font:700 18px {MO};letter-spacing:3px;fill:{INK}">// FULL STACK · BACKEND · AI / LLM ENGINEER</text></svg>
<rect x="62" y="506" width="12" height="4" fill="{RED}" style="animation:blink 1s step-end infinite"/>
<text x="84" y="512" style="font:700 12px {MO};letter-spacing:4px;fill:{RED}">EP.01 — THE WAY OF THE CODE</text>
<!-- seal -->
<g transform="translate(1100 470)"><g style="animation:stamp .7s 1.2s cubic-bezier(.3,1.6,.5,1) both">
<rect x="-52" y="-52" width="104" height="104" rx="10" fill="{PAPER}" fill-opacity=".6" stroke="{RED}" stroke-width="7" filter="url(#rough)"/>
<text y="-6" text-anchor="middle" style="font:900 40px {BR};fill:{RED}">二天</text><text y="36" text-anchor="middle" style="font:900 40px {BR};fill:{RED}">一流</text></g></g>
<text x="620" y="110" transform="rotate(-12 620 110)" style="font:900 italic 56px {IM};fill:{INK};paint-order:stroke;stroke:{PAPER};stroke-width:6">ZAN!!</text>
<text x="1130" y="60" writing-mode="tb" style="font:900 26px {BR};fill:{INK};letter-spacing:6px">剣禅一如</text>
</g>
<rect x="6" y="6" width="{W-12}" height="{H-12}" fill="none" stroke="{INK}" stroke-width="7" filter="url(#rough)"/>
</svg>'''
open("assets/hero.svg", "w").write(hero)

# ================= SECTION HEADERS =================
for fn, jp, en, sub in [("h1", "壱", "THE MAIN QUEST", "FLAGSHIP PROJECT"), ("h3", "参", "TRAINING RECORD", "365 DAYS OF STEEL"), ("h2", "弐", "WEAPONS OF CHOICE", "THE ARSENAL")]:
    open(f"assets/{fn}.svg", "w").write(f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="110" viewBox="0 0 1200 110">
<defs>{DEFS}</defs><style>{KF}</style>
<path d="M14 20 L1186 12 L1180 98 L20 104Z" fill="{INK}" filter="url(#rough)"/>
<rect x="20" y="16" width="1160" height="84" fill="url(#ht)" opacity=".25"/>
<circle cx="78" cy="58" r="34" fill="{RED}" filter="url(#rough)"/>
<text x="78" y="76" text-anchor="middle" style="font:900 50px {BR};fill:{PAPER}">{jp}</text>
<text x="136" y="66" style="font:900 40px {IM};letter-spacing:9px;fill:{PAPER};animation:fade .6s both">{en}</text>
<text x="138" y="88" style="font:700 11px {MO};letter-spacing:5px;fill:{GOLD}">— {sub}</text>
<path d="M720 56 H1110" stroke="{PAPER}" stroke-width="3" stroke-dasharray="400" style="--l:400;animation:ink 1.6s ease-out both"/>
<path d="M1110 56 l14 -9 l14 9 l-14 9Z" fill="{RED}"/><circle cx="1160" cy="56" r="5" fill="{GOLD}"/>
</svg>''')

# ================= CONNECT BANNER =================
links = [("GITHUB", "門"), ("WIWIA", "渦"), ("CONTACT", "文")]
cards = "".join(f'''<g transform="translate({100+i*360} 70)" style="animation:fade .5s {i*.15:.2f}s both"><rect width="280" height="80" fill="{INK}"/><rect x="6" y="6" width="268" height="68" fill="none" stroke="{GOLD}" stroke-width="1.5"/><text x="46" y="55" text-anchor="middle" style="font:900 36px {BR};fill:{RED}">{k}</text><text x="90" y="50" style="font:900 26px {IM};letter-spacing:5px;fill:{PAPER}">{n}</text></g>''' for i, (n, k) in enumerate(links))

# ================= FOOTER =================
W, H = 1200, 200
waves = "".join(f'<path d="M{x} 200 q30 -40 60 0 q30 -40 60 0" fill="none" stroke="{PAPER}" stroke-width="2" opacity=".18"/>' for x in range(0, 2400, 120))
open("assets/footer.svg", "w").write(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{DEFS}<clipPath id="fc"><rect width="{W}" height="{H}"/></clipPath></defs>
<style>{KF}
@keyframes t{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}</style>
<g clip-path="url(#fc)"><rect width="{W}" height="{H}" fill="{INK}"/><rect width="{W}" height="{H}" fill="url(#ht)" opacity=".45"/>
<g style="animation:drift 20s linear infinite" transform="translate(0 -20)">{waves}</g>
<g style="animation:drift 30s linear infinite" transform="translate(-60 -2)">{waves}</g>
<circle cx="110" cy="100" r="46" fill="{RED}" opacity=".9"/><circle cx="1090" cy="100" r="46" fill="none" stroke="{RED}" stroke-width="4" stroke-dasharray="6 8" style="transform-origin:1090px 100px;animation:spin 20s linear infinite"/>
<text x="1090" y="114" text-anchor="middle" style="font:900 40px {BR};fill:{RED}">完</text>
<text x="600" y="82" text-anchor="middle" style="font:900 42px {BR};fill:{PAPER};letter-spacing:12px">千日の稽古を鍛とし</text>
<text x="600" y="120" text-anchor="middle" style="font:700 14px {MO};fill:{GOLD};letter-spacing:4px">"A THOUSAND DAYS OF PRACTICE TO FORGE — TEN THOUSAND TO POLISH."</text>
<text x="600" y="150" text-anchor="middle" style="font:700 12px {MO};fill:{RED};letter-spacing:5px;animation:t 2.5s infinite">— TO BE CONTINUED —</text>
{petals(10, W+200, H, (7, 12))}</g>
</svg>''')
print("ok")

open("assets/connect.svg", "w").write(f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="220" viewBox="0 0 1200 220">
<defs>{DEFS}</defs><style>{KF}</style>
<rect width="1200" height="220" fill="{PAPER}"/><rect width="1200" height="220" fill="url(#ht)" opacity=".6"/>
<text x="600" y="48" text-anchor="middle" style="font:900 26px {IM};letter-spacing:8px;fill:{INK}">縁 · <tspan fill="{RED}">CROSS BLADES WITH ME</tspan></text>
{cards}
<text x="600" y="190" text-anchor="middle" style="font:700 12px {MO};letter-spacing:4px;fill:{INK};opacity:.7">OPEN TO COLLABS · LLM GATEWAYS · BACKEND SYSTEMS</text>
<rect x="6" y="6" width="1188" height="208" fill="none" stroke="{INK}" stroke-width="7" filter="url(#rough)"/>
</svg>''')
