#!/usr/bin/env python3
"""Gera os SVGs animados do perfil da organização.

Uso: python3 profile/tools/gen_assets.py profile/assets
A logo vem de profile/assets/logo.png. Cada peça sai em duas versões (escura e clara)."""
import os, math, random, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/user/.github/profile/assets"
os.makedirs(OUT, exist_ok=True)
SANS = "Inter, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'Fira Code', 'Cascadia Code', Consolas, 'DejaVu Sans Mono', Menlo, monospace"
CITY = "Hortolândia, SP"
SLOGAN = "NEXT EXPERIENCE, OUR FUTURE"
THEMES = {
    "dark": dict(sfx="", bg="#0d1117", surface="#111827", heroTop="#0b1226", heroMid="#090d1a", heroBot="#0d1117",
                 text="#e6edf3", muted="#8b949e", hair="#30363d", pill="#161b22", edge="#ffffff", edgeOp=0.07,
                 cyan="#22d3ee", violet="#8b5cf6", pink="#ec4899", green="#3fb950", amber="#d29922",
                 grad=["#22d3ee", "#8b5cf6", "#ec4899", "#8b5cf6", "#22d3ee"], gridOp=0.05, blobA=0.32, blobB=0.24,
                 partOp="0.1;0.8;0.1", sat="#ffffff", bubble="#1f2937", bubbleText="#e6edf3", glow=5),
    "light": dict(sfx="-light", bg="#ffffff", surface="#f6f8fa", heroTop="#eef2ff", heroMid="#f8fafc", heroBot="#ffffff",
                  text="#1f2328", muted="#656d76", hair="#d0d7de", pill="#f6f8fa", edge="#000000", edgeOp=0.12,
                  cyan="#0891b2", violet="#6d28d9", pink="#be185d", green="#1a7f37", amber="#9a6700",
                  grad=["#06b6d4", "#7c3aed", "#db2777", "#7c3aed", "#06b6d4"], gridOp=0.12, blobA=0.20, blobB=0.18,
                  partOp="0.2;0.9;0.2", sat="#1f2328", bubble="#e6edf3", bubbleText="#1f2328", glow=3),
}
def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def flow_gradient(gid, P, dur="6s", colors=None, user=None):
    c = colors or P["grad"]
    stops = "".join(f'<stop offset="{i/(len(c)-1):.3f}" stop-color="{col}"/>' for i, col in enumerate(c))
    if user:
        x0, w = user
        return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x0+w}" y2="0" spreadMethod="repeat">{stops}'
                f'<animate attributeName="x1" values="{x0};{x0+w}" dur="{dur}" repeatCount="indefinite"/><animate attributeName="x2" values="{x0+w};{x0+2*w}" dur="{dur}" repeatCount="indefinite"/></linearGradient>')
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0" spreadMethod="repeat">{stops}'
            f'<animate attributeName="x1" values="0;1" dur="{dur}" repeatCount="indefinite"/><animate attributeName="x2" values="1;2" dur="{dur}" repeatCount="indefinite"/></linearGradient>')

def sector(cx, cy, r, a0, a1):
    x0, y0 = cx + r*math.cos(math.radians(a0)), cy + r*math.sin(math.radians(a0))
    x1, y1 = cx + r*math.cos(math.radians(a1)), cy + r*math.sin(math.radians(a1))
    return f"M{cx:.1f} {cy:.1f} L{x0:.1f} {y0:.1f} A{r} {r} 0 0 1 {x1:.1f} {y1:.1f} Z"

def radar(cx, cy, r, color, dur="4s", rings=4, blips=()):
    out = [f'<circle cx="{cx}" cy="{cy}" r="{r*i/rings:.1f}" fill="none" stroke="{color}" stroke-opacity="{0.30 - i*0.05:.2f}"/>' for i in range(1, rings+1)]
    out.append(f'<line x1="{cx-r}" y1="{cy}" x2="{cx+r}" y2="{cy}" stroke="{color}" stroke-opacity="0.12"/><line x1="{cx}" y1="{cy-r}" x2="{cx}" y2="{cy+r}" stroke="{color}" stroke-opacity="0.12"/>')
    wedges = "".join(f'<path d="{sector(cx, cy, r, -90-(k+1)*5, -90-k*5)}" fill="{color}" fill-opacity="{0.38*(1-k/14):.3f}"/>' for k in range(14))
    out.append(f'<g>{wedges}<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy-r}" stroke="{color}" stroke-width="1.2"/><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{dur}" repeatCount="indefinite"/></g>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="2.5" fill="{color}"/>')
    for ang, dist, begin in blips:
        bx, by = cx + dist*r*math.cos(math.radians(ang)), cy + dist*r*math.sin(math.radians(ang))
        out.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="3" fill="{color}" opacity="0"><animate attributeName="opacity" values="0;1;0.6;0;0" keyTimes="0;0.05;0.4;0.7;1" dur="{dur}" begin="{begin}" repeatCount="indefinite"/>'
                   f'<animate attributeName="r" values="2;3.5;5;6" keyTimes="0;0.05;0.5;1" dur="{dur}" begin="{begin}" repeatCount="indefinite"/></circle>')
    return "".join(out)

def write(name, svg):
    path = os.path.join(OUT, name); open(path, "w", encoding="utf-8").write(svg); print(f"{name}: {os.path.getsize(path)/1024:.1f} KB")

# ------------------------------------------------------------------ banner
import base64
LOGO_B64 = base64.b64encode(open(os.path.join(OUT, "logo.png"), "rb").read()).decode()  # logo oficial, PNG com transparência
LOGO_W, LOGO_H = 580, round(580 * 362 / 1385)

def hero(P):
    random.seed(11)
    W, H = 1200, 400; cx, cy, R = 960, 200, 150
    phrases = ["dados abertos · código aberto · demo no ar"]
    t_type, t_hold, t_erase, t_gap = 1.8, 5.0, 0.8, 0.6  # digita, segura, apaga, pausa
    slot = t_type + t_hold + t_erase + t_gap; cycle = slot * len(phrases)
    kt = f"0;{t_type/cycle:.4f};{(t_type+t_hold)/cycle:.4f};{(t_type+t_hold+t_erase)/cycle:.4f};1"
    parts = []
    for _ in range(26):
        x, y = random.randint(20, 1180), random.randint(20, 380); r, d = random.choice([1, 1, 1.5, 2]), random.uniform(2.5, 6)
        col = P["cyan"] if random.random() < 0.6 else P["violet"]
        parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" opacity="0.3"><animate attributeName="opacity" values="{P["partOp"]}" dur="{d:.1f}s" begin="{random.uniform(0,3):.1f}s" repeatCount="indefinite"/><animate attributeName="cy" values="{y};{y-10};{y}" dur="{d*1.7:.1f}s" repeatCount="indefinite"/></circle>')
    clips, texts = [], []
    for i, ph in enumerate(phrases):
        beg, w = i*slot, int(len(ph)*11.6) + 6
        clips.append(f'<clipPath id="tc{i}"><rect x="112" y="310" width="0" height="34"><animate attributeName="width" values="0;{w};{w};0;0" keyTimes="{kt}" dur="{cycle}s" begin="{beg}s" repeatCount="indefinite"/></rect></clipPath>')
        texts.append(f'<g clip-path="url(#tc{i})"><text x="112" y="334" font-family="{MONO}" font-size="19" fill="{P["text"]}">{esc(ph)}</text></g>'
                     f'<rect x="112" y="316" width="10" height="22" fill="{P["cyan"]}" opacity="0"><animate attributeName="x" values="112;{112+w};{112+w};112;112" keyTimes="{kt}" dur="{cycle}s" begin="{beg}s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.51;1" dur="1s" repeatCount="indefinite"/></rect>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Nexxus: {SLOGAN.capitalize()}. {CITY}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{P["heroTop"]}"/><stop offset="0.55" stop-color="{P["heroMid"]}"/><stop offset="1" stop-color="{P["heroBot"]}"/></linearGradient>
<radialGradient id="blobA" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{P["violet"]}" stop-opacity="{P["blobA"]}"/><stop offset="1" stop-color="{P["violet"]}" stop-opacity="0"/></radialGradient>
<radialGradient id="blobB" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{P["cyan"]}" stop-opacity="{P["blobB"]}"/><stop offset="1" stop-color="{P["cyan"]}" stop-opacity="0"/></radialGradient>
{flow_gradient("grad", P, "5s")}
<filter id="logoshadow" x="-10%" y="-20%" width="120%" height="140%"><feDropShadow dx="0" dy="2" stdDeviation="4" flood-color="#1e1b4b" flood-opacity="0.45"/></filter>
<image id="logoimg" href="data:image/png;base64,{LOGO_B64}" x="76" y="{232 - LOGO_H}" width="{LOGO_W}" height="{LOGO_H}" preserveAspectRatio="xMidYMid meet"/>
<mask id="logomask" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><use href="#logoimg"/></mask>
<linearGradient id="shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff" stop-opacity="0"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0.75"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
<radialGradient id="logoglow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{P["cyan"]}" stop-opacity="0.22"/><stop offset="0.6" stop-color="{P["violet"]}" stop-opacity="0.10"/><stop offset="1" stop-color="{P["violet"]}" stop-opacity="0"/></radialGradient>
<clipPath id="sc"><rect x="80" y="250" width="0" height="32"><animate attributeName="width" values="0;640" dur="1.2s" begin="1.0s" fill="freeze"/></rect></clipPath>
<filter id="glow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="{P["glow"]}" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{P["cyan"]}" stroke-opacity="{P["gridOp"]}"/></pattern>
<clipPath id="round"><rect width="{W}" height="{H}" rx="16"/></clipPath>
{"".join(clips)}
</defs>
<g clip-path="url(#round)">
<rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>
<ellipse cx="160" cy="60" rx="320" ry="220" fill="url(#blobA)"><animate attributeName="cx" values="160;220;160" dur="11s" repeatCount="indefinite"/></ellipse>
<ellipse cx="1000" cy="360" rx="360" ry="200" fill="url(#blobB)"><animate attributeName="cy" values="360;300;360" dur="13s" repeatCount="indefinite"/></ellipse>
{"".join(parts)}
<g opacity="0.95">{radar(cx, cy, R, P["cyan"], "4s", 4, [(-40, 0.55, "0.9s"), (120, 0.8, "2.6s"), (200, 0.35, "3.4s"), (30, 0.9, "1.6s")])}</g>
<g transform="rotate(-18 {cx} {cy})"><ellipse cx="{cx}" cy="{cy}" rx="215" ry="78" fill="none" stroke="{P["violet"]}" stroke-opacity="0.5" stroke-dasharray="3 7"/>
<g><circle r="9" fill="{P["violet"]}" opacity="0.35"/><circle r="4" fill="{P["sat"]}"/><animateMotion dur="9s" repeatCount="indefinite" path="M{cx-215} {cy} a215 78 0 1 0 430 0 a215 78 0 1 0 -430 0"/></g></g>
<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.9s" begin="0.2s" fill="freeze"/><animateTransform attributeName="transform" type="translate" from="0 16" to="0 0" dur="0.9s" begin="0.2s" fill="freeze"/>
<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" dur="6s" repeatCount="indefinite"/>
<ellipse cx="{76 + LOGO_W/2:.0f}" cy="{232 - LOGO_H/2:.0f}" rx="{LOGO_W/2 + 30:.0f}" ry="{LOGO_H/2 + 16:.0f}" fill="url(#logoglow)"><animate attributeName="opacity" values="0.45;1;0.45" dur="4s" repeatCount="indefinite"/></ellipse>
<use href="#logoimg"{' filter="url(#logoshadow)"' if P["sfx"] else ''}/>
<g mask="url(#logomask)"><rect x="-300" y="{232 - LOGO_H - 12}" width="110" height="{LOGO_H + 24}" fill="url(#shine)" transform="skewX(-20)"><animate attributeName="x" values="-300;{76 + LOGO_W + 220};{76 + LOGO_W + 220}" keyTimes="0;0.28;1" dur="5.5s" begin="1.4s" repeatCount="indefinite"/></rect></g>
</g></g>
<g clip-path="url(#sc)"><text x="84" y="273" font-family="{MONO}" font-size="17" font-weight="700" letter-spacing="5" fill="url(#grad)">{esc(SLOGAN)}</text></g>
<text x="84" y="376" font-family="{MONO}" font-size="11" letter-spacing="3" fill="{P["muted"]}">{esc(CITY.upper())}</text>
<text x="84" y="334" font-family="{MONO}" font-size="19" fill="{P["violet"]}">&gt;</text>
{"".join(texts)}
<rect x="0" y="{H-2}" width="{W}" height="2" fill="url(#grad)"/>
</g></svg>'''
    write(f"hero{P['sfx']}.svg", svg)

# ------------------------------------------------------------------ cabeçalho de seção
def header(base, num, title, hint, P):
    W, H = 1000, 72; tx = 46; tend = tx + len(title)*14.5 + 22; hx = W - len(hint)*7.2 - 22
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}">
<defs>{flow_gradient("g"+num, P, "4s", user=(0, 400))}</defs>
<text x="0" y="50" font-family="{MONO}" font-size="13" fill="{P["cyan"]}">{num}</text><text x="25" y="50" font-family="{MONO}" font-size="13" fill="{P["muted"]}">/</text>
<text x="{tx}" y="50" font-family="{SANS}" font-size="15" font-weight="700" letter-spacing="4" fill="{P["text"]}">{esc(title)}</text>
<line x1="{tend:.0f}" y1="45.5" x2="{hx:.0f}" y2="45.5" stroke="{P["hair"]}" stroke-width="1"/>
<rect x="{tend:.0f}" y="44.5" width="56" height="2" rx="1" fill="url(#g{num})"><animate attributeName="x" values="{tend:.0f};{hx-56:.0f}" dur="3.2s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.9;1" dur="3.2s" repeatCount="indefinite"/></rect>
<text x="{W}" y="50" text-anchor="end" font-family="{MONO}" font-size="11" fill="{P["muted"]}">{esc(hint)}</text>
</svg>'''
    write(f"{base}{P['sfx']}.svg", svg)

# ------------------------------------------------------------------ cards
def illus_radar(x, y, w, h, color, P):
    cx, cy = x + w/2, y + h/2 + 4
    g = (f'<circle cx="{cx}" cy="{cy}" r="34" fill="{color}" fill-opacity="0.06" stroke="{color}" stroke-opacity="0.55"/>'
         f'<ellipse cx="{cx}" cy="{cy}" rx="34" ry="12" fill="none" stroke="{color}" stroke-opacity="0.3"/><ellipse cx="{cx}" cy="{cy}" rx="12" ry="34" fill="none" stroke="{color}" stroke-opacity="0.3"/>'
         f'<ellipse cx="{cx}" cy="{cy-18}" rx="28" ry="7" fill="none" stroke="{color}" stroke-opacity="0.22"/><ellipse cx="{cx}" cy="{cy+18}" rx="28" ry="7" fill="none" stroke="{color}" stroke-opacity="0.22"/>')
    sw = "".join(f'<path d="{sector(cx, cy, 34, -90-(k+1)*6, -90-k*6)}" fill="{color}" fill-opacity="{0.5*(1-k/10):.3f}"/>' for k in range(10))
    sw = f'<g>{sw}<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="3.5s" repeatCount="indefinite"/></g>'
    orb = (f'<g transform="rotate(-20 {cx} {cy})"><ellipse cx="{cx}" cy="{cy}" rx="58" ry="16" fill="none" stroke="{color}" stroke-opacity="0.45" stroke-dasharray="2 5"/>'
           f'<circle r="3" fill="{P["sat"]}"><animateMotion dur="5s" repeatCount="indefinite" path="M{cx-58} {cy} a58 16 0 1 0 116 0 a58 16 0 1 0 -116 0"/></circle></g>')
    lb = (f'<text x="{x+10}" y="{y+16}" font-family="{MONO}" font-size="9" fill="{color}" fill-opacity="0.85">NISAR · HH/HV</text>'
          f'<text x="{x+w-10}" y="{y+h-8}" text-anchor="end" font-family="{MONO}" font-size="9" fill="{color}" fill-opacity="0.85">Δσ⁰ -3.1 dB</text>'
          f'<rect x="{x+10}" y="{y+h-16}" width="46" height="3" rx="1.5" fill="{color}" fill-opacity="0.25"/><rect x="{x+10}" y="{y+h-16}" width="46" height="3" rx="1.5" fill="{color}"><animate attributeName="width" values="0;46;46;0" keyTimes="0;0.4;0.8;1" dur="4s" repeatCount="indefinite"/></rect>')
    return g + sw + orb + lb

def illus_chat(x, y, w, h, color, P):
    def bubble(bx, by, bw, text, right, begin, fill, tcolor):
        anchor, tx = ("end", bx + bw - 10) if right else ("start", bx + 10)
        return (f'<g opacity="0"><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.06;0.86;1" dur="7s" begin="{begin}s" repeatCount="indefinite"/>'
                f'<rect x="{bx}" y="{by}" width="{bw}" height="22" rx="8" fill="{fill}" stroke="{color}" stroke-opacity="0.3"/><text x="{tx}" y="{by+15}" text-anchor="{anchor}" font-family="{SANS}" font-size="10.5" fill="{tcolor}">{esc(text)}</text></g>')
    user = bubble(x + w - 186, y + 8, 176, "posso resgatar antes de 30 dias?", True, 0.2, P["bubble"], P["bubbleText"])
    dots = (f'<g opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.1;0.9;0.91;1" dur="7s" begin="1.0s" end="2.4s" repeatCount="indefinite"/>'
            + "".join(f'<circle cx="{x+22+i*9}" cy="{y+52}" r="2.5" fill="{color}"><animate attributeName="opacity" values="0.3;1;0.3" dur="0.9s" begin="{i*0.2}s" repeatCount="indefinite"/></circle>' for i in range(3)) + '</g>')
    lina = (f'<g opacity="0"><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.06;0.8;1" dur="7s" begin="2.4s" repeatCount="indefinite"/>'
            f'<rect x="{x+10}" y="{y+36}" width="214" height="36" rx="8" fill="{color}" fill-opacity="0.12" stroke="{color}" stroke-opacity="0.45"/>'
            f'<text x="{x+20}" y="{y+50}" font-family="{SANS}" font-size="10.5" fill="{P["text"]}">Não. O prazo mínimo é de 30 dias.</text>'
            f'<rect x="{x+20}" y="{y+56}" width="128" height="11" rx="3" fill="{color}" fill-opacity="0.22"/><text x="{x+24}" y="{y+64.5}" font-family="{MONO}" font-size="8.5" fill="{color}">fonte: regulamento · item 7.2</text></g>')
    tag = f'<text x="{x+10}" y="{y+h-8}" font-family="{MONO}" font-size="9" fill="{color}" fill-opacity="0.85">32/32 no gabarito · 0 regras inventadas</text>'
    return user + dots + lina + tag

def illus_nodes(x, y, w, h, color, P):
    cx, cy = x + w/2 + 24, y + h/2 + 4
    nodes = [(cx-96, cy-6), (cx-66, cy+30), (cx+62, cy-28), (cx+116, cy+18), (cx+14, cy-36), (cx-22, cy+36)]
    out = []
    for i, (nx, ny) in enumerate(nodes, start=1):
        L = math.hypot(nx-cx, ny-cy)
        out.append(f'<line x1="{cx}" y1="{cy}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="{color}" stroke-opacity="0.55" stroke-dasharray="{L:.0f}" stroke-dashoffset="{L:.0f}"><animate attributeName="stroke-dashoffset" values="{L:.0f};0;0;{L:.0f}" keyTimes="0;0.25;0.8;1" dur="6s" begin="{i*0.35:.2f}s" repeatCount="indefinite"/></line>')
        out.append(f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="5" fill="{P["surface"]}" stroke="{color}" stroke-width="1.5"><animate attributeName="r" values="4;6;4" dur="2.4s" begin="{i*0.3:.1f}s" repeatCount="indefinite"/></circle>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="16" fill="{color}" fill-opacity="0.15"><animate attributeName="r" values="12;22;12" dur="2.4s" repeatCount="indefinite"/><animate attributeName="fill-opacity" values="0.25;0;0.25" dur="2.4s" repeatCount="indefinite"/></circle>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="8" fill="{color}"/><text x="{cx}" y="{cy+28}" text-anchor="middle" font-family="{MONO}" font-size="9" fill="{color}">match</text>')
    out.append(f'<text x="{x+10}" y="{y+16}" font-family="{MONO}" font-size="9" fill="{color}" fill-opacity="0.85">crise → relato → voluntários</text>')
    return "".join(out)

def card(base, num, tag, title, desc, link, status, illus, accent_key, P):
    W, H = 380, 290; accent = P[accent_key]
    if status == "LIVE":
        st = (f'<circle cx="{W-56}" cy="33" r="3.5" fill="{P["green"]}"><animate attributeName="opacity" values="1;0.2;1" dur="1.4s" repeatCount="indefinite"/></circle>'
              f'<circle cx="{W-56}" cy="33" r="3.5" fill="none" stroke="{P["green"]}"><animate attributeName="r" values="3.5;9" dur="1.4s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.8;0" dur="1.4s" repeatCount="indefinite"/></circle>'
              f'<text x="{W-46}" y="37" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{P["green"]}">LIVE</text>')
    else:
        st = f'<text x="{W-22}" y="37" text-anchor="end" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{P["amber"]}">CÓDIGO</text>'
    d = "".join(f'<text x="22" y="{106 + i*18}" font-family="{SANS}" font-size="13" fill="{P["muted"]}">{esc(l)}</text>' for i, l in enumerate(desc))
    ix, iy, iw, ih = 20, 162, W-40, 92
    illu = {"radar": illus_radar, "chat": illus_chat, "nodes": illus_nodes}[illus](ix, iy, iw, ih, accent, P)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}: {esc(' '.join(desc))}">
<defs>{flow_gradient("cg"+num, P, "4s", [accent, P["violet"], accent])}
<pattern id="cgrid{num}" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M16 0H0V16" fill="none" stroke="{accent}" stroke-opacity="0.08"/></pattern>
<radialGradient id="cglow{num}" cx="0" cy="0" r="1"><stop offset="0" stop-color="{accent}" stop-opacity="0.14"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>
<clipPath id="cr{num}"><rect width="{W}" height="{H}" rx="14"/></clipPath><clipPath id="ci{num}"><rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="10"/></clipPath></defs>
<g clip-path="url(#cr{num})"><rect width="{W}" height="{H}" fill="{P["bg"]}"/><rect width="{W}" height="{H}" fill="url(#cglow{num})"/><rect x="22" y="0" width="64" height="2" fill="url(#cg{num})"/></g>
<text x="22" y="37" font-family="{MONO}" font-size="10.5" letter-spacing="1" fill="{accent}">{esc(tag)}</text>
{st}
<text x="22" y="80" font-family="{SANS}" font-size="22" font-weight="700" fill="{P["text"]}">{esc(title)}</text>
<text x="{W-22}" y="80" text-anchor="end" font-family="{MONO}" font-size="30" font-weight="700" fill="{accent}" fill-opacity="0.16">{num}</text>
{d}
<g clip-path="url(#ci{num})"><rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="{P["surface"]}"/><rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="url(#cgrid{num})"/>
<rect x="{ix}" y="{iy}" width="{iw}" height="18" fill="{accent}" fill-opacity="0.05"><animate attributeName="y" values="{iy-18};{iy+ih}" dur="3.2s" repeatCount="indefinite"/></rect>{illu}</g>
<g font-family="{MONO}" font-size="12.5" fill="{P["cyan"]}"><text x="22" y="{H-16}">{esc(link)}</text>
<g transform="translate({22 + len(link)*7.6 + 6},{H-26})"><path d="M0 8 L8 0 M2 0 H8 V6" fill="none" stroke="{P["cyan"]}" stroke-width="1.6" stroke-linecap="round"><animateTransform attributeName="transform" type="translate" values="0 0;2 -2;0 0" dur="1.6s" repeatCount="indefinite"/></path></g></g>
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{P["edge"]}" stroke-opacity="{P["edgeOp"]}"/>
</svg>'''
    write(f"{base}{P['sfx']}.svg", svg)

# ------------------------------------------------------------------ stack
def stack(P):
    W = 1000
    rows = [[("TypeScript", "#3178c6"), ("React", "#61dafb"), ("Vite", "#bd34fe"), ("NestJS", "#e0234e"), ("Node.js", "#5fa04e"), ("Python", "#3776ab"), ("FastAPI", "#009688")],
            [("PostgreSQL", "#336791"), ("Docker", "#2496ed"), ("nginx", "#009639"), ("Caddy", "#22b638"), ("IBM watsonx", "#0f62fe"), ("Google Gemini", "#8e75ff"), ("MapLibre GL", "#396cb2")]]
    H = 8 + len(rows)*44; out, k = [], 0
    for ri, row in enumerate(rows):
        widths = [int(30 + len(n)*7.2 + 16) for n, _ in row]
        x = (W - (sum(widths) + 10*(len(row)-1)))/2; y = 4 + ri*44
        for (n, col), w in zip(row, widths):
            dl = k*0.06
            out.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.5s" begin="{dl:.2f}s" fill="freeze"/><animateTransform attributeName="transform" type="translate" from="0 10" to="0 0" dur="0.5s" begin="{dl:.2f}s" fill="freeze"/>'
                       f'<rect x="{x:.0f}" y="{y}" width="{w}" height="32" rx="16" fill="{P["pill"]}" stroke="{P["hair"]}"/>'
                       f'<circle cx="{x+18:.0f}" cy="{y+16}" r="4" fill="{col}"><animate attributeName="opacity" values="1;0.35;1" dur="2.2s" begin="{dl*3:.2f}s" repeatCount="indefinite"/></circle>'
                       f'<circle cx="{x+18:.0f}" cy="{y+16}" r="4" fill="none" stroke="{col}" stroke-opacity="0.7"><animate attributeName="r" values="4;9" dur="2.2s" begin="{dl*3:.2f}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.7;0" dur="2.2s" begin="{dl*3:.2f}s" repeatCount="indefinite"/></circle>'
                       f'<text x="{x+30:.0f}" y="{y+21}" font-family="{SANS}" font-size="13" font-weight="600" fill="{P["text"]}">{esc(n)}</text></g>')
            x += w + 10; k += 1
    write(f"stack{P['sfx']}.svg", f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Stack">{"".join(out)}</svg>')

# ------------------------------------------------------------------ princípios
def principles(P):
    W, H = 1000, 112
    items = [("Demo no ar", "endereço público, sem login", P["green"]), ("Prova junto", "fonte citada e testes no CI", P["cyan"]),
             ("Código aberto", "MIT, com README que explica", P["violet"]), ("IA declarada", "dizemos onde e como usamos", P["pink"])]
    cw = W/4; out = []
    for i, (t, s, col) in enumerate(items):
        x = i*cw + 22; ix, iy = x, 28
        if i == 0:
            icon = (f'<rect x="{ix:.0f}" y="{iy}" width="34" height="26" rx="4" fill="none" stroke="{col}" stroke-width="1.6"/><line x1="{ix:.0f}" y1="{iy+8}" x2="{ix+34:.0f}" y2="{iy+8}" stroke="{col}" stroke-width="1.6"/>'
                    f'<circle cx="{ix+28:.0f}" cy="{iy+17}" r="3" fill="{col}"><animate attributeName="opacity" values="1;0.2;1" dur="1.4s" repeatCount="indefinite"/></circle>')
        elif i == 1:
            icon = (f'<rect x="{ix+3:.0f}" y="{iy-2}" width="26" height="32" rx="3" fill="none" stroke="{col}" stroke-width="1.6"/><rect x="{ix+8:.0f}" y="{iy+6}" width="16" height="4" rx="1" fill="{col}" fill-opacity="0.5"/>'
                    f'<rect x="{ix+8:.0f}" y="{iy+13}" width="16" height="4" rx="1" fill="{col}"><animate attributeName="fill-opacity" values="0.3;1;0.3" dur="2s" repeatCount="indefinite"/></rect><rect x="{ix+8:.0f}" y="{iy+20}" width="10" height="4" rx="1" fill="{col}" fill-opacity="0.5"/>'
                    f'<path d="M{ix+22:.0f} {iy+28} l4 4 l8 -9" fill="none" stroke="{P["green"]}" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="20" stroke-dashoffset="20"><animate attributeName="stroke-dashoffset" values="20;0;0;20" keyTimes="0;0.3;0.8;1" dur="3s" repeatCount="indefinite"/></path>')
        elif i == 2:
            icon = (f'<text x="{ix:.0f}" y="{iy+24}" font-family="{MONO}" font-size="24" font-weight="700" fill="{col}">&lt;/&gt;</text><rect x="{ix+44:.0f}" y="{iy+6}" width="3" height="20" fill="{col}"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>')
        else:
            icon = (f'<g transform="translate({ix+17:.0f},{iy+14})"><path d="M0 -14 C2 -4 4 -2 14 0 C4 2 2 4 0 14 C-2 4 -4 2 -14 0 C-4 -2 -2 -4 0 -14Z" fill="{col}"><animateTransform attributeName="transform" type="scale" values="1;0.75;1" dur="2.2s" repeatCount="indefinite"/></path>'
                    f'<path d="M12 -12 C12.6 -9 13.4 -8.4 16 -8 C13.4 -7.6 12.6 -7 12 -4 C11.4 -7 10.6 -7.6 8 -8 C10.6 -8.4 11.4 -9 12 -12Z" fill="{col}" fill-opacity="0.8"><animateTransform attributeName="transform" type="scale" values="0.6;1.1;0.6" dur="2.2s" begin="0.4s" repeatCount="indefinite"/></path></g>')
        sep = f'<line x1="{i*cw:.0f}" y1="22" x2="{i*cw:.0f}" y2="92" stroke="{P["hair"]}"/>' if i else ""
        out.append(f'{sep}{icon}<text x="{x:.0f}" y="86" font-family="{SANS}" font-size="15" font-weight="700" fill="{P["text"]}">{esc(t)}</text><text x="{x:.0f}" y="104" font-family="{SANS}" font-size="12" fill="{P["muted"]}">{esc(s)}</text>')
    write(f"principios{P['sfx']}.svg", f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Como a gente trabalha">{"".join(out)}</svg>')

# ------------------------------------------------------------------ time: um tile por pessoa (cada um vira um link para o LinkedIn)
def member(base, name, ini, accent_key, idx, P):
    W, H = 240, 150; cx, cy = 120, 50; col = P[accent_key]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(name)} no LinkedIn">
<circle cx="{cx}" cy="{cy}" r="27" fill="{col}" fill-opacity="0.12"/>
<circle cx="{cx}" cy="{cy}" r="32" fill="none" stroke="{col}" stroke-width="1.5" stroke-dasharray="44 16 10 16" stroke-linecap="round"><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{7+idx}s" repeatCount="indefinite"/></circle>
<text x="{cx}" y="{cy+7}" text-anchor="middle" font-family="{SANS}" font-size="19" font-weight="800" fill="{col}">{ini}</text>
<text x="{cx}" y="114" text-anchor="middle" font-family="{SANS}" font-size="15" font-weight="600" fill="{P["text"]}">{esc(name)}</text>
<g transform="translate({cx-38},126)"><rect width="18" height="18" rx="3" fill="#0a66c2"/><text x="9" y="13.5" text-anchor="middle" font-family="{SANS}" font-size="11.5" font-weight="800" fill="#ffffff">in</text>
<text x="25" y="13.5" font-family="{SANS}" font-size="12.5" fill="{P["muted"]}">LinkedIn</text>
<path d="M78 12 L85 5 M80 5 H85 V10" fill="none" stroke="{P["muted"]}" stroke-width="1.4" stroke-linecap="round"><animateTransform attributeName="transform" type="translate" values="0 0;2 -2;0 0" dur="1.6s" repeatCount="indefinite"/></path></g>
</svg>'''
    write(f"{base}{P['sfx']}.svg", svg)

# ------------------------------------------------------------------ história do time (transparente)
def story(P):
    W, H = 1000, 108
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Aprender, conectar e construir. Somos quatro estudantes de Engenharia da Computação do UNASP, em {CITY}.">
<defs>{flow_gradient("sg", P, "5s")}
<clipPath id="sclip"><rect x="0" y="0" width="0" height="70"><animate attributeName="width" values="0;{W}" dur="1.1s" begin="0.2s" fill="freeze"/></rect></clipPath></defs>
<rect x="0" y="18" width="4" height="46" rx="2" fill="url(#sg)"/>
<g clip-path="url(#sclip)"><text x="24" y="52" font-family="{SANS}" font-size="31" font-weight="800" letter-spacing="-0.5" fill="url(#sg)">Aprender, conectar e construir.</text></g>
<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.8s" begin="0.9s" fill="freeze"/>
<text x="24" y="94" font-family="{SANS}" font-size="15" fill="{P["text"]}">Somos quatro estudantes de Engenharia da Computação do UNASP, em {esc(CITY)}.</text></g>
</svg>'''
    write(f"story{P['sfx']}.svg", svg)

# ------------------------------------------------------------------ botões
def button(base, label, accent_key, P):
    w = int(len(label)*8.2 + 74); H = 40; col = P[accent_key]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{H}" viewBox="0 0 {w} {H}" role="img" aria-label="{esc(label)}">
<rect x="0.5" y="0.5" width="{w-1}" height="{H-1}" rx="20" fill="{P["pill"]}" stroke="{P["hair"]}"/>
<circle cx="22" cy="20" r="3.5" fill="{col}"><animate attributeName="opacity" values="1;0.3;1" dur="1.6s" repeatCount="indefinite"/></circle>
<text x="36" y="25" font-family="{MONO}" font-size="13" fill="{P["text"]}">{esc(label)}</text>
<path d="M{w-30} 25 L{w-20} 15 M{w-27} 15 H{w-20} V22" fill="none" stroke="{col}" stroke-width="1.7" stroke-linecap="round"/>
</svg>'''
    write(f"{base}{P['sfx']}.svg", svg)

# ------------------------------------------------------------------ rodapé
def footer(P):
    W, H = 1000, 64
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Feito em {CITY}. Código sob licença MIT.">
<defs>{flow_gradient("fg", P, "5s")}</defs>
<rect x="0" y="0" width="{W}" height="1" fill="url(#fg)"/>
<text x="{W/2}" y="34" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{P["muted"]}">// feito com café em {esc(CITY)}  ·  código sob licença MIT</text>
<text x="{W/2 - 4}" y="56" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{P["cyan"]}">nexxus.earth</text>
<rect x="{W/2 + 44}" y="46" width="6" height="12" fill="{P["cyan"]}"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>
</svg>'''
    write(f"footer{P['sfx']}.svg", svg)

for P in THEMES.values():
    hero(P)
    card("card-nexxus", "01", "NASA SPACE APPS 2026", "Nexxus", ["Mudanças na superfície da Terra vistas pelo", "radar do satélite NISAR, num globo que", "qualquer pessoa explora. Dados abertos da NASA."], "nexxus.earth", "LIVE", "radar", "cyan", P)
    card("card-lina", "02", "HACKLAB GLINA 2026", "Compliance Chat", ["A Lina responde dúvidas sobre regulamento,", "taxas e KYC em português simples e mostra", "o trecho exato da fonte em cada resposta."], "lina.nexxus.earth", "LIVE", "chat", "violet", P)
    card("card-matchhelp", "03", "UNASP + IBM 2026", "MatchHelp", ["Conecta instituições em situação de crise", "a voluntários qualificados, a partir de um", "relato em linguagem natural. IBM watsonx."], "github.com/Nexxus-Hackathon", "CÓDIGO", "nodes", "pink", P)
    button("btn-site", "nexxus.earth", "cyan", P); button("btn-lina", "lina.nexxus.earth", "pink", P)
    header("h-time", "01", "TIME E CONTATO", f"quem somos · {CITY}", P)
    header("h-projetos", "02", "PROJETOS", "3 hackathons · 3 produtos", P)
    header("h-stack", "03", "STACK", "o que a gente usa", P)
    header("h-processo", "04", "COMO A GENTE TRABALHA", "quatro regras", P)
    header("h-contato", "05", "CONTATO", "fala com a gente", P)
    stack(P); principles(P); footer(P); story(P)
    for i, (base, name, ini, key) in enumerate([("team-gabriel", "Gabriel Yoshino", "GY", "cyan"), ("team-mateus", "Mateus Nunes", "MN", "violet"), ("team-vitor", "Vitor Parra", "VP", "pink"), ("team-lais", "Laís Melo", "LM", "green")]):
        member(base, name, ini, key, i, P)
