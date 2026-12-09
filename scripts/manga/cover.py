from common import *

def vortex(cx, cy, R, count, r0, r1, wsel):
    d = {w: [] for w in wsel}
    for _ in range(count):
        u = R.random(); r = r0 + (r1 - r0) * u ** .85; a = R.uniform(0, math.tau)
        cl = math.sin(a * 3 + r * .011) + math.sin(a * 7 - r * .023) + math.sin(a * 13 + r * .005) * .6
        if cl < R.uniform(-.9, 1.1): continue
        if R.random() > 1.3 - r / (r1 * .82): continue
        L = R.uniform(14, 85) * (.6 + r / r1); da = L / r
        r2 = r + R.gauss(0, 3.5) - L * .06
        x0, y0 = cx + math.cos(a) * r, cy + math.sin(a) * r * .78
        x1, y1 = cx + math.cos(a + da) * r2, cy + math.sin(a + da) * r2 * .78
        xm, ym = cx + math.cos(a + da / 2) * (r + r2) / 2 * 1.004, cy + math.sin(a + da / 2) * (r + r2) / 2 * .78 * 1.004
        w = R.choice(wsel)
        d[w].append(f'M{n(x0,0)} {n(y0,0)}Q{n(2*xm-(x0+x1)/2,0)} {n(2*ym-(y0+y1)/2,0)} {n(x1,0)} {n(y1,0)}')
    return {w: ''.join(v) for w, v in d.items()}

def sword(x, y, h, tilt, R):
    bw = h * R.uniform(.035, .05); g = h * R.uniform(.16, .22); gy = -h * R.uniform(.7, .78)
    pts = [(-bw, 0), (-bw * .9, gy), (-g, gy), (-g, gy - bw * 1.6), (-bw * .7, gy - bw * 1.6), (-bw * .6, -h * .96), (-bw * 1.3, -h), (bw * 1.3, -h), (bw * .6, -h * .96),
           (bw * .7, gy - bw * 1.6), (g, gy - bw * 1.6), (g, gy), (bw * .9, gy), (bw, 0)]
    c, s = math.cos(tilt), math.sin(tilt)
    return poly_d([(x + px * c - py * s, y + px * s + py * c) for px, py in pts])

def spear(x, y, h, tilt, R):
    w = h * .012
    pts = [(-w, 0), (-w, -h * .86), (-w * 4, -h * .87), (0, -h), (w * 4, -h * .87), (w, -h * .86), (w, 0)]
    c, s = math.cos(tilt), math.sin(tilt)
    d = poly_d([(x + px * c - py * s, y + px * s + py * c) for px, py in pts])
    if R.random() < .5:   # tattered banner
        by = -h * R.uniform(.55, .8); bl = h * R.uniform(.18, .3); bh = h * .2
        b = [(w, by)] + [(w + bl * i / 6, by + (R.uniform(-.12, .12) + (i % 2) * .1) * bh) for i in range(1, 7)] + [(w + bl * (1 - i / 5) * R.uniform(.7, 1.1), by + bh * (.5 + i * .12)) for i in range(5)] + [(w, by + bh * .9)]
        d += poly_d([(x + px * c - py * s, y + px * s + py * c) for px, py in b])
    return d

def build(out):
    R = random.Random(1997); H = 1500
    cx, cy, er = 610, 385, 132
    body = []
    body.append(f'<path class="k" d="{panel([(M, M), (W - M, M), (W - M, H - M), (M, H - M)], R)}"/>')
    # --- sky: swirling scratch-hatched vortex round the eclipse
    vx = vortex(cx, cy, R, 3600, er * 1.5, 900, [.8, 1.3, 2.1])
    body.append('<g clip-path="url(#pc)">')
    for w, d in vx.items():
        body.append(f'<path class="hs" d="{d}" stroke-width="{w}" opacity="{ {.8:.55,1.3:.7,2.1:.85}[w] }"/>')
    # --- focus lines, three flickering variants
    for i in range(3):
        body.append(f'<path class="p f{i+1}" d="{focus_lines(cx, cy, er*1.55, 1050, 120, R, wmax=13, rjit=.5)}"/>')
    # --- corona: jagged burst + dry rays
    cor = []
    k = 96
    for i in range(k):
        a = math.tau * i / k; r = er * (1.16 + (R.random() ** 2.4) * 1.0 if i % 2 else 1.08 + R.random() * .08)
        cor.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    body.append(f'<g class="cor"><path class="p" d="{poly_d(cor)}" filter="url(#rough)"/></g>')
    body.append(f'<circle class="p" cx="{cx}" cy="{cy}" r="{er*1.04}"/>')
    # moon: slides shut
    body.append(f'<g class="moon"><path class="k" d="{blob(cx, cy, er*1.02, R, 40, .012)}"/><path class="hs" d="{hatch((cx-er, cy-er, cx+er, cy+er, lambda x, y: .5 if math.hypot(x-cx, y-cy) < er*.9 and x+y > cx+cy+30 else 0), -.9, 9, R, 10, 40)}" stroke-width=".9" opacity=".35"/></g>')
    # --- horizon glow + battlefield silhouette
    hz = 1300
    glow = hatch((M, hz - 200, W - M, hz + 6, lambda x, y: max(0, (y - (hz - 200)) / 200) ** 1.5 * (1.15 - abs(x - 600) / 1000)), .02, 3.6, R, 30, 170, wob=.03)
    body.append(f'<path class="hs" d="{glow}" stroke-width="1.5" opacity=".9"/>')
    g = [(M, H - M), (M, hz + 10)]
    x = M
    while x < W - M:
        x += R.uniform(8, 46); g.append((min(x, W - M), hz + 12 * math.sin(x * .011) + R.gauss(0, 7) - 26 * math.exp(-((x - 860) / 160) ** 2)))
    g.append((W - M, H - M))
    sil = poly_d(g)
    for _ in range(26):
        sx = R.uniform(60, 1140); sil += sword(sx, hz + 14, R.uniform(40, 120), R.gauss(0, .25), R)
    for _ in range(7):
        sx = R.uniform(60, 1140); sil += spear(sx, hz + 14, R.uniform(120, 210), R.gauss(0, .13), R)
    body.append(f'<path class="k" d="{sil}"/>')
    big = ''
    for sx, sh, tl_ in [(120, 250, -.2), (238, 170, .14), (420, 210, -.07), (792, 190, .22), (968, 280, -.12), (1085, 200, .3)]:
        big += sword(sx, H - M + 30, sh + 60, tl_, R)
    body.append(f'<path class="k" d="{big}" stroke="#e6e0cf" stroke-width="2.2" stroke-linejoin="round" filter="url(#fine)"/>')
    body.append(f'<path class="hs" d="{hatch((M, hz + 20, W - M, H - M, lambda x, y: .16), .05, 11, R, 10, 60)}" stroke-width="1" opacity=".5"/>')
    body.append('</g>')
    # --- SFX: ゴゴゴゴ tumbling down the left edge, hollow and shaking
    sfx = []
    for i, (sx, sy, sz, rot) in enumerate([(78, 262, 180, -9), (168, 428, 150, 6), (104, 588, 128, -7), (196, 716, 104, 9)]):
        t, _ = jp('ゴ', sz, 0, 0, cls='k', extra='stroke="#e6e0cf" stroke-width="7" stroke-linejoin="round" paint-order="stroke"')
        sfx.append(f'<g transform="translate({sx} {sy}) rotate({rot})"><g class="sh" style="animation-delay:-{i*.15:.2f}s">{t}</g></g>')
    body.append(f'<g filter="url(#rough)">{"".join(sfx)}</g>')
    # --- vertical chapter title, right edge
    t1, a1 = jp('第一話', 58, 1096, 86, vertical=True, fnt=JP2, line=1.08)
    t2, a2 = jp('烙印の開発者', 80, 1096, 296, vertical=True, line=1.04)
    box = rough_poly([(1052, 70), (1140, 70), (1140, 86 + a1 + 26), (1052, 86 + a1 + 26)], R, 1.5, 14)
    body.append(f'<g filter="url(#fine)"><path class="p" d="{poly_d(box)}"/>{t1.replace("class=\"p\"", "class=\"k\"")}<g class="jit">{t2.replace("<path ", "<path stroke=\"#070707\" stroke-width=\"10\" paint-order=\"stroke\" stroke-linejoin=\"round\" ")}</g></g>')
    # --- TITLE
    tl = []
    red = drybrush(30, 1215, 1175, 905, 46, R, 34, .12)
    tl.append(f'<g class="slash"><path class="r" d="{red}"/></g>')
    sa = 300 * 640 / width('LOUIS', TITLE, 300); sb = 300 * 1010 / width('MUDRACK', TITLE, 300)
    d1, g1, _ = dual('LOUIS', TITLE, sa, 34, 9)
    d2, g2, _ = dual('MUDRACK', TITLE, sb, 30, 8)
    tdefs = d1 + d2
    tl.append(f'<g class="ttl"><g transform="translate(86 975) rotate(-5)">{g1}<g transform="translate(18 {n(sb*.78)})">{g2}</g></g></g>')
    tl.append(f'<path class="k" d="{speed_lines(90, 690, 1130, 1240, math.radians(-5), 70, R, wmax=5, lmin=.05, lmax=.35)}{speed_lines(90, 690, 1130, 1240, math.radians(-38), 26, R, wmax=4, lmin=.04, lmax=.16)}" opacity=".9"/>')
    # blood: hits the title, then runs
    bl = splatter(905, 900, R, 34, 70, ang=-.45, spread=1.6, reach=6)
    drips = ''
    for dx, L, w in [(880, 150, 9), (912, 235, 12), (935, 95, 7), (958, 180, 8)]:
        drips += f'<path class="r drip" d="M{dx-w/2} 900 L{dx+w/2} 900 L{dx+w*.35} {900+L-w} Q{dx+w*.6} {900+L} {dx} {900+L+w*.4} Q{dx-w*.6} {900+L} {dx-w*.35} {900+L-w}Z"/>'
    tl.append(f'<g class="hit" filter="url(#fine)"><path class="r" d="{bl}"/>{drips}</g>')
    body.append(''.join(tl))
    # --- chapter line
    c1, _ = text('CHAPTER ONE', NARR, 50, 600, 1420, 'middle', tracking=9, extra='stroke="#e6e0cf" stroke-width="1.2"')
    c2, _ = text('THE BRANDED DEVELOPER', NARR, 36, 600, 1460, 'middle', tracking=10, extra='stroke="#e6e0cf" stroke-width=".8"')
    body.append(f'<g filter="url(#fine)"><path class="k" d="{panel([(214, 1374), (986, 1370), (990, 1476), (210, 1476)], R, 3)}"/>{c1}{c2}</g>')
    # --- embers
    ecss, eel = embers(60, 1140, 800, 1480, 46, R, rise=(350, 1000), size=(2.5, 6))
    body.append(eel)
    body.append(f'<path class="p" d="{specks(M, M, W - M, H - M, 260, R)}" opacity=".5"/>')
    css = (ecss
        + '@keyframes close{0%{transform:translate(-118px,-62px);animation-timing-function:steps(24)}75%,100%{transform:translate(0,0)}}.moon{animation:close 24s step-end infinite}'
        + anim('cor', 160, {0: 'transform:scale(.93);opacity:.85', 120: 'transform:scale(1.24);opacity:1', 122: 'transform:scale(1.02);opacity:1', 124: 'transform:scale(1.15);opacity:1', 128: 'transform:scale(1.07);opacity:1'}, extra=FB)
        + anim('ttl', 60, {0: 'opacity:0;' + tr(0, 0), 2: 'opacity:1;' + tr(-22, 10), 3: 'opacity:1;' + tr(14, -7), 4: 'opacity:1;' + tr(-5, 3), 5: 'opacity:1;' + tr(0, 0), 58: 'opacity:0;' + tr(0, 0)})
        + anim('slash', 60, {0: 'opacity:1;transform:scaleX(0)', 1: 'opacity:1;transform:scaleX(.55)', 2: 'opacity:1;transform:scaleX(1)', 58: 'opacity:0;transform:scaleX(1)'}, extra='transform-box:fill-box;transform-origin:0 100%')
        + anim('hit', 60, {0: 'opacity:0;transform:scale(.4)', 3: 'opacity:1;transform:scale(1.25)', 4: 'opacity:1;transform:scale(1)', 58: 'opacity:0;transform:scale(1)'}, extra='transform-box:fill-box;transform-origin:30% 20%')
        + '@keyframes drip{0%,6.6667%{transform:scaleY(.06);animation-timing-function:steps(12)}46.6667%,100%{transform:scaleY(1)}}.drip{animation:drip 9s step-end infinite;transform-box:fill-box;transform-origin:50% 0}')
    defs = tdefs + f'<clipPath id="pc"><rect x="{M}" y="{M}" width="{W-2*M}" height="{H-2*M}"/></clipPath>'
    write('cover.svg', page(H, R, ''.join(body), css, defs, 'Cover. LOUIS MUDRACK, chapter one: The Branded Developer. An eclipse closes over a field of swords.', top=True, bottom=True), out)

if __name__ == '__main__':
    build(sys.argv[1])
