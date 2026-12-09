from common import *
from cover import sword, spear

HOL = 'stroke="#e6e0cf" stroke-width="{w}" stroke-linejoin="round" paint-order="stroke"'   # hollow SFX: black body, paper rim
SOL = 'stroke="#070707" stroke-width="{w}" stroke-linejoin="round" paint-order="stroke"'   # solid SFX: paper body, ink rim

def sfx(chars, R, cls='k', style=HOL, sw=7, flt='rough', fnt=None, jitter=.15):
    """chars: [(char, x, y, size, rot)] -> shaking brush katakana."""
    out = []
    for i, (ch, x, y, sz, rot) in enumerate(chars):
        t, _ = jp(ch, sz, 0, 0, cls=cls, extra=style.format(w=sw), fnt=fnt or JP)
        out.append(f'<g transform="translate({x} {y}) rotate({rot})"><g class="sh" style="animation-delay:-{(i % 4) * jitter:.2f}s">{t}</g></g>')
    return f'<g filter="url(#{flt})">{"".join(out)}</g>'

def flick(make, cls='p', op=1, slow=False):
    return ''.join(f'<path class="{cls} {"g" if slow else "f"}{i+1}" d="{make()}" opacity="{op}"/>' for i in range(3))

def clip(id_, pts):
    return f'<clipPath id="{id_}"><path d="{poly_d(pts)}"/></clipPath>'

def inv_caption(lines, x, y, size, R, rot=0, pad=20, lead=1.18):
    """Inverse caption: ink box, paper lettering, paper keyline."""
    ws = [width(l, NARR, size, tracking=size * .03) for l in lines]
    bw = max(ws) + pad * 2; bh = size * lead * len(lines) + pad * 1.5
    box = rough_poly([(0, 0), (bw, 0), (bw, bh), (0, bh)], R, 1.6, 16)
    out = [f'<path class="k" d="{poly_d(box)}" stroke="#e6e0cf" stroke-width="3.2" stroke-linejoin="round"/>']
    for i, l in enumerate(lines):
        t, _ = text(l, NARR, size, pad, pad * .55 + size * (.82 + lead * i), cls='p', tracking=size * .03, extra='stroke="#e6e0cf" stroke-width="1"')
        out.append(t)
    return f'<g transform="translate({n(x)} {n(y)}) rotate({rot})">{"".join(out)}</g>', bw, bh

# ---------------------------------------------------------------- page 1
def p1_top(out):
    R = random.Random(11); H = 340
    P = [(M, M), (W - M, M), (W - M, H - G), (M, H - G)]
    b = [f'<path class="k" d="{panel(P, R)}"/><g clip-path="url(#pc)">']
    hz = H - G - 26
    dens = lambda x, y: min(1, max(0, (y - (hz - 230)) / 150)) ** 1.3 * (.25 + .75 * min(1, max(0, (x - 420) / 260)))
    b.append(f'<path class="hs" d="{hatch((M, hz - 230, W - M, hz + 20, dens), .02, 3.1, R, 16, 95, skip=.05, wob=.03)}" stroke-width="1.5" opacity=".9"/>')
    b.append(f'<path class="hs" d="{hatch((M, M, W - M, hz, lambda x, y: .22), 1.31, 13, R, 30, 110)}" stroke-width=".9" opacity=".4"/>')
    # skyline with the tower
    sk = [(M, H), (M, hz - 14)]; x = M
    while x < W - M:
        w = R.uniform(22, 80); h = R.uniform(10, 70) * (1 if R.random() < .8 else 1.5) * (.5 if x < 560 else 1)
        sk += [(x, hz - h), (x + w, hz - h)]
        if R.random() < .3: sk += [(x + w, hz - h - 14), (x + w + 4, hz - h - 14)]
        x += w
    sk += [(W - M, hz), (W - M, H)]
    tw = 634
    tower = (f'M{tw-10} {hz}L{tw-5} {hz-128}L{tw+5} {hz-128}L{tw+10} {hz}Z' + blob(tw, hz - 136, 20, R, 14, .05)
             + f'M{tw-4} {hz-152}L{tw-1.5} {hz-206}L{tw+1.5} {hz-206}L{tw+4} {hz-152}Z')
    b.append(f'<path class="k" d="{poly_d(sk)}{tower}" stroke="#070707" stroke-width="3" stroke-linejoin="round"/>')
    # rain: stepped, seamless
    P_ = 240; sl = -.3
    rd = []
    for _ in range(150):
        x = R.uniform(M - 60, W + 180); y = R.uniform(0, P_); L = R.uniform(34, 130)
        for k in range(-1, 3):
            rd.append(f'M{n(x + sl*P_*k)} {n(y + P_*k)}l{n(sl*L)} {n(L)}')
    b.append(f'<g class="rain"><path class="hs" d="{"".join(rd)}" stroke-width="1.7" opacity=".9"/></g>')
    c1, bw, bh = caption(['BERLIN.'], 54, 46, 70, R, rot=-2)
    c2, _, _ = caption(['THE SKY HAS NOT', 'CLEARED IN YEARS.'], 70, 170, 40, R, rot=1)
    b.append(c1 + c2)
    b.append('</g>')
    b.append(sfx([('ザ', 676, 190, 178, -8), ('ア', 836, 166, 148, 5), ('ア', 966, 150, 122, -4), ('ァ', 1070, 126, 84, 9)], R, sw=8))
    css = f'@keyframes rain{{from{{transform:translate(0,0)}}to{{transform:translate({n(sl*P_)}px,{P_}px)}}}}.rain{{animation:rain .6s steps(4) infinite}}'
    write('p1-top.svg', page(H, R, ''.join(b), css, clip('pc', P), 'Narration: Berlin. The sky has not cleared in years. Rain hammers a black skyline.', top=True), out)

def p1_mid(out):
    R = random.Random(23); H = 480
    A = [(M, G), (850, G), (752, H - G), (M, H - G)]
    B = [(868, G), (W - M, G), (W - M, H - G), (770, H - G)]
    b = [f'<path class="k" d="{panel(A, R)}"/>']
    b.append('<g clip-path="url(#ca)">')
    b.append(f'<path class="hs" d="{hatch((M, G, 860, H - G, lambda x, y: max(0, min(1, (x - 330) / 500 + (y - 240) / 900))), -.62, 6.5, R, 16, 70)}" stroke-width="1.1" opacity=".75"/>')
    b.append(f'<path class="hs" d="{hatch((M, G, 860, H - G, lambda x, y: max(0, min(1, (x - 480) / 420))), .78, 7.5, R, 14, 60)}" stroke-width="1" opacity=".65"/>')
    ecss, eel = embers(60, 800, 200, 470, 14, R, cls='a', rise=(200, 420), size=(2.5, 5.5), tracks=4)
    b.append(eel + '</g>')
    c1, bw, bh = caption(['HE FOUNDED ANISOCIAL.DE —', "A HEARTH FOR GERMANY'S", 'ANIME AND MANGA FAITHFUL.'], 50, 46, 40, R, rot=-1)
    c2, _, _ = inv_caption(['IT WAS TOO BIG TO BE', 'CALLED A SIDE PROJECT.'], 84, 296, 44, R, rot=1.5)
    b.append(c1 + c2)
    # right panel: paper, black focus lines, the hit
    hx, hy = 1012, 246
    b.append(f'<path d="{panel(B, R)}" fill="none" stroke="#070707" stroke-width="5" stroke-linejoin="round"/>')
    b.append('<g clip-path="url(#cb)">')
    b.append(f'<path d="{poly_d(B)}" fill="url(#toneK)" opacity=".55"/>')
    b.append(flick(lambda: focus_lines(hx, hy, 150, 520, 110, R, wmax=22, rjit=.3), 'k'))
    b.append('</g>')
    # ドン bursts out of its frame, over the gutter
    burst = []
    k = 26
    for i in range(k):
        a = math.tau * i / k; r = (132 if i % 2 else 205) * R.uniform(.85, 1.15)
        burst.append((hx - 6 + math.cos(a) * r * .98, hy + math.sin(a) * r * 1.12))
    b.append(f'<g filter="url(#rough)"><path class="p" d="{poly_d(burst)}" stroke="#070707" stroke-width="5" stroke-linejoin="miter"/></g>')
    b.append(f'<path class="k" d="{splatter(828, 396, R, 13, 34, ang=2.4, spread=2, reach=5)}"/>')
    b.append(sfx([('ド', 908, 236, 196, -7), ('ン', 936, 404, 176, 6)], R, cls='k', style=SOL, sw=3, flt='rough'))
    write('p1-mid.svg', page(H, R, ''.join(b), ecss, clip('ca', A) + clip('cb', B), 'Narration: He founded anisocial.de, a hearth for Germany\'s anime and manga faithful. It was too big to be called a side project. Sound effect: DON.'), out)

def p1_roar(out):
    """Tall SFX panel that sits left of a linked GIF. Its slanted edge leaves a wedge gutter."""
    R = random.Random(31); Wd, H = 313, 466
    A = [(0, 0), (232, 0), (297, H), (0, H)]
    b = [f'<rect class="p" width="{Wd}" height="{H}"/><path class="k" d="{panel(A, R)}"/>', '<g clip-path="url(#ca)">']
    b.append(flick(lambda: focus_lines(520, 250, 250, 640, 70, R, wmax=12, a0=math.pi * .62, a1=math.pi * 1.38, rjit=.25)))
    b.append(f'<path class="hs" d="{hatch((0, 0, 300, H, lambda x, y: max(0, .9 - x / 200)), 1.2, 6, R, 12, 60)}" stroke-width="1" opacity=".6"/>')
    b.append('</g>')
    b.append(f'<path class="k" d="{splatter(262, 60, R, 9, 30, ang=.4, spread=2.2, reach=5)}{specks(236, 0, Wd, H, 26, R)}"/>')
    b.append(sfx([('グ', 36, 168, 150, -6), ('オ', 30, 296, 132, 5), ('オ', 56, 404, 112, -5), ('ォ', 172, 452, 76, 10)], R, cls='p', style=SOL, sw=9, flt='rough'))
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wd} {H}" width="100%" role="img" aria-label="Sound effect: GUOOO, a roar."><title>Sound effect: GUOOO, a roar.</title>'
         f'<defs>{FILTERS}{clip("ca", A)}</defs><style>{BASECSS}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{"".join(b)}</svg>')
    write('p1-roar.svg', s, out)

def p1_bot(out):
    R = random.Random(41); H = 310
    P = [(M, G), (W - M, G), (W - M, H - M), (M, H - M)]
    b = [f'<path class="k" d="{panel(P, R)}"/><g clip-path="url(#pc)">']
    b.append(flick(lambda: speed_lines(M, G, W - M, H - M, math.radians(-7), 90, R, wmax=9, lmin=.15, lmax=.8), op=.9))
    b.append(f'<path class="p cut" d="{sliver(20, 300, 1190, 96, 30, .7)}"/><path class="k" d="{sliver(120, 281, 1100, 110, 7, .6)}"/>')
    b.append('</g>')
    c1, _, _ = caption(['FULL-STACK. TYPESCRIPT.', 'HE CUTS FROM BOTH ENDS.'], 54, 70, 40, R, rot=-1.5)
    b.append(c1)
    b.append(sfx([('ズ', 748, 244, 164, -12), ('バ', 892, 216, 146, -6), ('ッ', 1030, 188, 116, 4)], R, cls='p', style=SOL, sw=10, flt='rough'))
    css = anim('cut', 20, {0: 'opacity:1;' + tr(0, 0), 14: 'opacity:0;' + tr(0, 0), 16: 'opacity:1;' + tr(-40, 8), 17: 'opacity:1;' + tr(14, -3)})
    write('p1-bot.svg', page(H, R, ''.join(b), css, clip('pc', P), 'Narration: Full-stack. TypeScript. He cuts from both ends. Sound effect: ZUBA, a slash.', bottom=True), out)

# ---------------------------------------------------------------- page 2
def p2_top(out):
    R = random.Random(53); H = 270
    P = [(M, M), (W - M, M), (W - M, H - G), (M, H - G)]
    b = [f'<path class="k" d="{panel(P, R)}"/><g clip-path="url(#pc)">']
    b.append(f'<path class="hs" d="{hatch((M, M, W - M, H - G, lambda x, y: max(0, 1 - (y - M) / 190) ** 1.6 * (.4 + .6 * abs(math.sin(x * .006)))), 1.57, 5, R, 18, 120, wob=.02)}" stroke-width="1.1" opacity=".8"/>')
    b.append(f'<path class="hs" d="{hatch((M, M, W - M, H - G, lambda x, y: max(0, (x - 700) / 600) * .9), -.5, 7, R, 14, 70)}" stroke-width="1" opacity=".6"/>')
    ecss, eel = embers(60, 1140, 150, 270, 16, R, cls='a', rise=(120, 260), size=(2.5, 5.5), tracks=4)
    b.append(eel + '</g>')
    c1, _, _ = caption(['YET EVERY STRUGGLER', 'BEARS A BRAND.'], 56, 56, 46, R, rot=-1.5)
    c2, _, _ = inv_caption(['THIS IS HIS.'], 770, 148, 50, R, rot=2)
    b.append(c1 + c2)
    b.append(sfx([('ゴ', 880, 112, 84, -8), ('ゴ', 968, 104, 72, 5), ('ゴ', 1046, 118, 60, -4)], R, sw=5))
    write('p2-top.svg', page(H, R, ''.join(b), ecss, clip('pc', P), 'Narration: Yet every struggler bears a brand. This is his.', top=True), out)

def p2_gag(out):
    R = random.Random(67); H = 610
    A = [(M, G), (410, G), (322, H - M), (M, H - M)]
    B = [(428, G), (W - M, G), (W - M, H - M), (340, H - M)]
    b = [f'<path class="k" d="{panel(A, R)}"/><path class="k" d="{panel(B, R)}"/>']
    def gloom(x0, x1, dens, ymax):
        d = []; x = x0
        while x < x1:
            L = ymax * R.uniform(.25, 1) ** 1.4; d.append(sliver(x, G, x + R.gauss(0, 2), G + L, R.uniform(1, 4.2), .1)); x += R.uniform(3, 13) / dens
        return ''.join(d)
    b.append(f'<g clip-path="url(#cb)">{flick(lambda: gloom(430, W - M, 1, 300), op=.85)}')
    b.append(f'<path class="hs" d="{hatch((340, 330, W - M, H - M, lambda x, y: max(0, (y - 330) / 250) ** 1.6 * .8), .04, 6, R, 20, 120)}" stroke-width="1.1" opacity=".55"/></g>')
    b.append(f'<g clip-path="url(#ca)">{flick(lambda: gloom(M, 420, 1.4, 540), op=.8)}<path d="{poly_d(A)}" fill="url(#tone)" opacity=".16"/></g>')
    bar = rough_poly([(176, 240), (214, 236), (196, 392), (166, 394)], R, 2.5, 20)
    b.append(sfx([('ズ', 40, 214, 176, -6), ('ン', 84, 548, 160, 5)], R, sw=8, flt='rough')
             + f'<g filter="url(#rough)"><g class="sh" style="animation-delay:-.15s"><path class="k" d="{poly_d(bar)}" stroke="#e6e0cf" stroke-width="7" stroke-linejoin="round" paint-order="stroke"/></g></g>')
    c1, bw, bh = caption(['HE STILL HAS NOT WATCHED', 'EVERY SEASON OF'], 468, 64, 40, R, rot=-1)
    b.append(c1)
    so = 300 * 640 / width('ONE PIECE.', TITLE, 300)
    d1, g1, _ = dual('ONE PIECE.', TITLE, so, 26, 6)
    b.append(f'<g transform="translate(476 372) rotate(-3)"><g class="op">{g1}</g></g>')
    c2, _, _ = inv_caption(['…OVER A THOUSAND', 'EPISODES REMAIN.', 'THE NIGHT IS LONG.'], 660, 404, 38, R, rot=1)
    b.append(c2)
    b.append(f'<path class="p" d="{specks(M, G, W - M, H - M, 120, R)}" opacity=".45"/>')
    css = anim('op', 40, {0: tr(0, 0), 30: tr(0, 9), 31: tr(-3, 14), 32: tr(2, 11), 33: tr(0, 12), 38: tr(0, 5)})
    write('p2-gag.svg', page(H, R, ''.join(b), css, d1 + clip('ca', A) + clip('cb', B), 'Narration: He still has not watched every season of One Piece. Over a thousand episodes remain. The night is long. Sound effect: ZUUN, gloom.', bottom=True), out)

# ---------------------------------------------------------------- closing
def end_top(out):
    R = random.Random(71); H = 118
    P = [(M, M), (W - M, M), (W - M, H - G), (M, H - G)]
    b = [f'<path class="k" d="{panel(P, R)}"/><g clip-path="url(#pc)">']
    b.append(flick(lambda: speed_lines(M, M, W - M, H - G, 0, 60, R, wmax=5, lmin=.1, lmax=.7), op=.8))
    b.append('</g>')
    b.append(sfx([('ゴ', 150 + i * 190, 92 + (i % 2) * 5, 74 - i * 4, (-6, 5, -4, 7, -5)[i]) for i in range(1)] + [('オ', 150 + i * 190, 90 + (i % 2) * 6, 72 - i * 5, (-6, 5, -4, 7, -5)[i]) for i in range(1, 5)], R, cls='p', style=SOL, sw=7))
    write('end-top.svg', page(H, R, ''.join(b), '', clip('pc', P), 'Sound effect: GOOOO, a low roar of wind.', top=True), out)

def end(out):
    R = random.Random(83); H = 640
    P = [(M, G), (W - M, G), (W - M, H - G), (M, H - G)]
    b = [f'<path class="k" d="{panel(P, R)}"/><g clip-path="url(#pc)">']
    b.append(f'<path class="hs" d="{hatch((M, 380, W - M, H - G, lambda x, y: max(0, (y - 380) / 250) ** 1.7 * (1.1 - abs(x - 600) / 900)), .02, 3.8, R, 30, 170, wob=.03)}" stroke-width="1.4" opacity=".85"/>')
    g = [(M, H), (M, 590)]; x = M
    while x < W - M:
        x += R.uniform(8, 40); g.append((min(x, W - M), 596 + 10 * math.sin(x * .013) + R.gauss(0, 5)))
    g.append((W - M, H))
    b.append(f'<path class="k" d="{poly_d(g)}"/>')
    big = ''
    for sx, sh, tl_ in [(104, 150, -.22), (226, 96, .16), (398, 120, -.08), (640, 84, .1), (838, 132, .2), (1010, 176, -.14), (1118, 110, .3)]:
        big += sword(sx, H - G + 26, sh + 50, tl_, R)
    b.append(f'<path class="k" d="{big}" stroke="#e6e0cf" stroke-width="2.2" stroke-linejoin="round" filter="url(#fine)"/>')
    b.append(flick(lambda: focus_lines(600, 300, 330, 900, 60, R, wmax=9, rjit=.4), op=.55, slow=True))
    ecss, eel = embers(50, 1150, 300, 640, 70, R, rise=(260, 620), size=(2.5, 6.5), tracks=8)
    b.append(eel + '</g>')
    s1 = 300 * 330 / width('TO BE', TITLE, 300); s2 = 300 * 900 / width('CONTINUED', TITLE, 300)
    d1, g1, _ = dual('TO BE', TITLE, s1, 28, 6)
    d2, g2, _ = dual('CONTINUED', TITLE, s2, 30, 7)
    b.append(f'<g class="tbc"><g transform="translate(96 250) rotate(-4)">{g1}<g transform="translate(40 {n(s2*.8)})">{g2}</g></g></g>')
    tz, az = jp('つづく', 104, 1096, 76, vertical=True, line=1.06, extra='stroke="#070707" stroke-width="10" paint-order="stroke" stroke-linejoin="round"')
    b.append(f'<g filter="url(#fine)"><g class="jit">{tz}</g></g>')
    # blood hits, then runs
    hx, hy = 520, 150
    drips = ''
    for dx, L, w in [(488, 120, 8), (516, 210, 12), (540, 84, 7), (566, 150, 9)]:
        drips += f'<path class="r drip" d="M{dx-w/2} {hy} L{dx+w/2} {hy} L{dx+w*.35} {hy+L-w} Q{dx+w*.6} {hy+L} {dx} {hy+L+w*.4} Q{dx-w*.6} {hy+L} {dx-w*.35} {hy+L-w}Z"/>'
    b.append(f'<g class="hit" filter="url(#fine)"><path class="r" d="{splatter(hx, hy, R, 36, 80, ang=2.6, spread=2.2, reach=6)}"/>{drips}</g>')
    css = (ecss
        + anim('tbc', 54, {0: 'opacity:1;' + tr(0, 0), 50: 'opacity:0;' + tr(0, 0), 52: 'opacity:1;' + tr(-16, 8), 53: 'opacity:1;' + tr(9, -5)})
        + anim('hit', 54, {0: 'opacity:1;transform:scale(1)', 50: 'opacity:0;transform:scale(.4)', 53: 'opacity:1;transform:scale(1.25)'}, extra='transform-box:fill-box;transform-origin:60% 30%')
        + '@keyframes drip{0%{transform:scaleY(.06);animation-timing-function:steps(12)}44.4444%,92.5926%{transform:scaleY(1)}92.6%,100%{transform:scaleY(.06)}}.drip{animation:drip 8.1s step-end infinite;transform-box:fill-box;transform-origin:50% 0}')
    write('end.svg', page(H, R, ''.join(b), css, d1 + d2 + clip('pc', P), 'To be continued. Embers rise over a black field.'), out)

def link(out, name, tag, label_text, alt, seed, fit, last=False):
    R = random.Random(seed); H = 216 if last else 200
    bot = H - (M if last else 0)
    cut = 236
    A = [(M, G), (cut + 44, G), (cut - 8, bot), (M, bot)]
    B = [(cut + 62, G), (W - M, G), (W - M, bot), (cut + 10, bot)]
    b = [f'<path class="p" d="{panel(A, R)}" stroke="#070707" stroke-width="5" stroke-linejoin="round"/><path class="k" d="{panel(B, R)}"/>']
    b.append(f'<g clip-path="url(#ca)"><path d="{poly_d(A)}" fill="url(#toneK)" opacity=".4"/></g>')
    ty = G + (bot - G) / 2
    lines = tag.split('|')
    for i, l in enumerate(lines):
        t, tw_ = text(l, NARR, 42, M + 20 + i * 8, ty + (i - (len(lines) - 1) / 2) * 46 + 15, cls='k', tracking=1.5, extra='stroke="#e6e0cf" stroke-width="9" paint-order="stroke" stroke-linejoin="round"')
        t2, _ = text(l, NARR, 42, M + 20 + i * 8, ty + (i - (len(lines) - 1) / 2) * 46 + 15, cls='k', tracking=1.5, extra='stroke="#070707" stroke-width="1.2"')
        b.append(t + t2)
    b.append(f'<g clip-path="url(#cb)">{flick(lambda: speed_lines(cut, G, W - M, bot, math.radians(-3), 46, R, wmax=6, lmin=.08, lmax=.55), op=.5, slow=True)}</g>')
    sz = min(300 * fit / width(label_text, TITLE, 300), 150)
    d1, g1, tw_ = dual(label_text, TITLE, sz, 0, 4, flt='rough')
    x0 = cut + 62 + ((W - M - cut - 62) - tw_) / 2
    b.append(f'<g transform="translate({n(x0)} {n(ty + sz * .33)}) rotate(-1.5)">{g1}</g>')
    write(name, page(H, R, ''.join(b), '', d1 + clip('ca', A) + clip('cb', B), alt, bottom=last), out)

# ---------------------------------------------------------------- row spacers
def spacers(out):
    for H in (466, 597):
        R = random.Random(H)
        left = torn_side(H, R)
        d = poly_d([(M, 0)] + left + [(M, H)])
        write(f'edge-l-{H}.svg', f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {M} {H}" width="100%"><path fill="{PAPER}" d="{d}"/><path fill="{INK}" opacity=".5" d="{specks(12, 0, M, H, 14, R, 1.4)}"/></svg>', out)
        write(f'edge-r-{H}.svg', f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {M} {H}" width="100%"><rect fill="{PAPER}" width="{M}" height="{H}"/><path fill="{INK}" opacity=".5" d="{specks(0, 0, M, H, 18, R, 1.4)}"/></svg>', out)
    R = random.Random(5)
    write('gutter-466.svg', f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {G} 466" width="100%"><rect fill="{PAPER}" width="{G}" height="466"/><path fill="{INK}" opacity=".5" d="{specks(0, 0, G, 466, 16, R, 1.3)}"/></svg>', out)

def build(out):
    p1_top(out); p1_mid(out); p1_roar(out); p1_bot(out); p2_top(out); p2_gag(out); end_top(out); end(out)
    link(out, 'link-site.svg', 'THE|HEARTH', 'ANISOCIAL.DE', 'The hearth: anisocial.de', 91, 760)
    link(out, 'link-mail.svg', 'SEND A|RAVEN', 'BUSINESS@ANISOCIAL.DE', 'Send a raven: business@anisocial.de', 97, 800, last=True)
    spacers(out)

if __name__ == '__main__':
    build(sys.argv[1])
