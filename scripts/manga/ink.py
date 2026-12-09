"""Scripted ink primitives: hatching, speed lines, splatter, torn edges, embers, rain."""
import math, random
INK = '#070707'; PAPER = '#e6e0cf'; RED = '#a3100c'; W = 1200; M = 24; G = 16

def n(v, p=1):
    s = f'{v:.{p}f}'
    if '.' in s: s = s.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s

def poly_d(pts, close=True, p=1):
    return 'M' + 'L'.join(f'{n(x,p)} {n(y,p)}' for x, y in pts) + ('Z' if close else '')

def rough_edge(a, b, R, amp=2.0, step=14):
    """Points from a to b (excl. b) with perpendicular jitter -> hand-cut ink edge."""
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy)
    k = max(1, int(L / step)); nx, ny = -dy / L, dx / L
    out = [a]
    for i in range(1, k):
        t = (i + R.uniform(-.3, .3)) / k; o = R.gauss(0, amp)
        out.append((a[0] + dx * t + nx * o, a[1] + dy * t + ny * o))
    return out

def rough_poly(pts, R, amp=2.0, step=14):
    out = []
    for i in range(len(pts)):
        out += rough_edge(pts[i], pts[(i + 1) % len(pts)], R, amp, step)
    return out

def sliver(x0, y0, x1, y1, w, bias=.35):
    """Tapered pen stroke as a closed quad (fat near start)."""
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    mx, my = x0 + dx * bias, y0 + dy * bias
    return f'M{n(x0)} {n(y0)}L{n(mx+nx)} {n(my+ny)}L{n(x1)} {n(y1)}L{n(mx-nx)} {n(my-ny)}Z'

def focus_lines(cx, cy, r0, r1, count, R, wmax=9, a0=0, a1=math.tau, clump=.5, rjit=.35):
    """Radial focus lines pointing at (cx,cy): fat outside, needle-sharp inside."""
    d = []; a = a0
    while len(d) < count:
        a = R.uniform(a0, a1)
        burst = 1 if R.random() > clump else R.randint(2, 5)
        for _ in range(burst):
            aa = a + R.gauss(0, .012)
            ri = r0 * (1 + abs(R.gauss(0, rjit))); ro = r1 * R.uniform(.75, 1.1)
            if ro <= ri: continue
            w = wmax * R.uniform(.15, 1) ** 1.6
            d.append(sliver(cx + math.cos(aa) * ro, cy + math.sin(aa) * ro, cx + math.cos(aa) * ri, cy + math.sin(aa) * ri, w, .12))
    return ''.join(d)

def speed_lines(x0, y0, x1, y1, ang, count, R, wmax=7, lmin=.3, lmax=1.0):
    """Parallel speed lines filling the box, direction ang (radians)."""
    d = []; ca, sa = math.cos(ang), math.sin(ang)
    diag = math.hypot(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for _ in range(count):
        off = R.uniform(-diag / 2, diag / 2); along = R.uniform(-diag / 2, diag / 2)
        L = diag * R.uniform(lmin, lmax) * .5
        px = cx - sa * off + ca * along; py = cy + ca * off + sa * along
        w = wmax * R.uniform(.12, 1) ** 2
        d.append(sliver(px - ca * L, py - sa * L, px + ca * L, py + sa * L, w, R.uniform(.2, .6)))
    return ''.join(d)

def hatch(region, ang, spacing, R, lmin=18, lmax=70, skip=.12, wob=.06, cross=False):
    """Scratchy hatching as open strokes. region(x,y)->density 0..1. Returns path d (stroke it)."""
    x0, y0, x1, y1, dens = region
    d = []; ca, sa = math.cos(ang), math.sin(ang)
    diag = math.hypot(x1 - x0, y1 - y0); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    off = -diag / 2
    while off < diag / 2:
        t = -diag / 2
        while t < diag / 2:
            L = R.uniform(lmin, lmax)
            px = cx - sa * off + ca * t; py = cy + ca * off + sa * t
            if x0 <= px <= x1 and y0 <= py <= y1 and R.random() < dens(px, py) and R.random() > skip:
                a2 = ang + R.gauss(0, wob)
                d.append(f'M{n(px,0)} {n(py,0)}l{n(math.cos(a2)*L,0)} {n(math.sin(a2)*L,0)}')
            t += L * R.uniform(.7, 1.5)
        off += spacing * R.uniform(.55, 1.5)
    return ''.join(d)

def blob(cx, cy, r, R, k=11, jag=.28):
    pts = []
    for i in range(k):
        a = math.tau * i / k; rr = r * (1 + R.uniform(-jag, jag))
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    # smooth closed quadratic through midpoints
    mids = [((pts[i][0] + pts[(i + 1) % k][0]) / 2, (pts[i][1] + pts[(i + 1) % k][1]) / 2) for i in range(k)]
    d = f'M{n(mids[-1][0])} {n(mids[-1][1])}'
    for i in range(k): d += f'Q{n(pts[i][0])} {n(pts[i][1])} {n(mids[i][0])} {n(mids[i][1])}'
    return d + 'Z'

def splatter(cx, cy, R, size=60, count=70, ang=None, spread=math.pi, reach=5.0):
    """Ink hit: core blobs, flung teardrops, specks."""
    d = [blob(cx, cy, size, R, 14, .4)]
    for _ in range(4):
        d.append(blob(cx + R.gauss(0, size * .7), cy + R.gauss(0, size * .7), size * R.uniform(.3, .7), R))
    for _ in range(count):
        a = R.uniform(0, math.tau) if ang is None else ang + R.gauss(0, spread / 3)
        dist = size * (1 + abs(R.gauss(0, 1)) * reach * .5)
        r = max(1.2, size * .16 * R.random() ** 2.2 * (1.6 - min(1.4, dist / (size * reach))))
        x, y = cx + math.cos(a) * dist, cy + math.sin(a) * dist
        if R.random() < .45:   # teardrop flung outward
            L = r * R.uniform(3, 9)
            d.append(sliver(x + math.cos(a) * L, y + math.sin(a) * L, x - math.cos(a) * r, y - math.sin(a) * r, r * 2.2, .82))
        d.append(blob(x, y, r, R, 7, .3))
    return ''.join(d)

def specks(x0, y0, x1, y1, count, R, rmax=2.2):
    d = []
    for _ in range(count):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1); r = rmax * R.random() ** 2 + .5
        if R.random() < .25:
            a = R.uniform(0, math.tau); L = R.uniform(4, 22)
            d.append(sliver(x, y, x + math.cos(a) * L, y + math.sin(a) * L, r * .8, .5))
        else:
            d.append(f'M{n(x-r)} {n(y)}l{n(r)} {n(-r*R.uniform(.6,1.3))}l{n(r)} {n(r)}l{n(-r)} {n(r*R.uniform(.6,1.3))}Z')
    return ''.join(d)

def drybrush(x0, y0, x1, y1, width, R, fibers=40, gap=.35):
    """Dry-brush streak: many broken parallel fibres."""
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy, ux
    d = []
    for i in range(fibers):
        o = (i / (fibers - 1) - .5) * width + R.gauss(0, width / fibers)
        edge = 1 - abs(o) / (width / 2)          # fibres thin out toward the edge
        t = R.uniform(-.04, .1) * L * (1.2 - edge)
        end = L * (1 - R.uniform(0, .25) * (1.3 - edge))
        while t < end:
            seg = R.uniform(.08, .5) * L * (.4 + edge)
            e = min(end, t + seg)
            w = R.uniform(.6, width / fibers * 2.6) * (.5 + edge)
            d.append(sliver(x0 + ux * t + nx * o, y0 + uy * t + ny * o, x0 + ux * e + nx * (o + R.gauss(0, 1)), y0 + uy * e + ny * (o + R.gauss(0, 1)), w, R.uniform(.2, .5)))
            t = e + R.uniform(0, gap) * L * (.25 + (1 - edge))
    return ''.join(d)

def torn_side(H, R, base=9, amp=7, step=11):
    """x offsets for a torn left edge, pinned to `base` at both ends so stacked images join."""
    k = max(2, int(H / step)); xs = []; v = 0
    for i in range(k + 1):
        v = v * .55 + R.gauss(0, amp * .55)
        if R.random() < .07: v += R.choice([-1, 1]) * amp * 1.4
        f = min(1, i / 3, (k - i) / 3)
        xs.append((max(1, min(base + amp * 1.9, base + v * f)), H * i / k))
    xs[0] = (base, 0); xs[-1] = (base, H)
    return xs

def sheet_d(H, R, top=False, bottom=False):
    """Old-paper sheet outline: torn left edge, worn top/bottom when this image starts/ends a page."""
    left = torn_side(H, R)
    pts = []
    if top:
        k = 40; pts += [(W * (1 - i / k), max(0, R.gauss(2.5, 1.6)) if 0 < i < k else 2.5) for i in range(k)]
        left[0] = (left[0][0], 2.5)
    else: pts += [(W, 0)]
    pts += left
    if bottom:
        k = 40; pts[-1] = (left[-1][0], H - 2.5)
        pts += [(W * i / k, H - max(0, R.gauss(2.5, 1.6)) if i < k else H - 2.5) for i in range(1, k + 1)]
    else: pts += [(W, H)]
    return poly_d(pts)

def embers(x0, x1, y0, y1, count, R, cls='e', rise=(300, 800), size=(2, 6), tick=.15, tracks=7):
    """Drifting embers/ash on a few shared stepped tracks (moves every 2 ticks). Returns (css, svg)."""
    css = []; els = []; tr = []
    for t in range(tracks):
        N = R.choice([18, 22, 26, 30, 36]); h = R.uniform(*rise); sway = R.uniform(-150, 170)
        T = N * 2 * tick; tr.append((N, T))
        css.append(f'@keyframes {cls}m{t}{{from{{transform:translate(0,0)}}to{{transform:translate({n(sway)}px,{n(-h)}px)}}}}'
                   f'@keyframes {cls}o{t}{{0%{{opacity:0}}{n(100/N,3)}%{{opacity:1}}{n(100*(N-3)/N,3)}%{{opacity:.5}}{n(100*(N-1)/N,3)}%{{opacity:0}}}}'
                   f'.{cls}{t}{{animation:{cls}m{t} {n(T,2)}s steps({N}) infinite,{cls}o{t} {n(T,2)}s step-end infinite}}')
    for i in range(count):
        x = R.uniform(x0, x1); y = R.uniform(y0, y1); s = R.uniform(*size) * R.choice([1, 1, 1, 1.8])
        t = i % tracks; N, T = tr[t]; dl = R.randrange(N) * 2 * tick
        pts = [(x + math.cos(a) * s * R.uniform(.4, 1), y + math.sin(a) * s * R.uniform(.4, 1)) for a in [j * math.tau / 5 + R.uniform(-.4, .4) for j in range(5)]]
        els.append(f'<path class="e {cls}{t}" style="animation-delay:-{n(dl,2)}s" d="{poly_d(pts)}"/>')
    return ''.join(css), ''.join(els)

def rain(x0, y0, x1, y1, R, count=170, slant=-.28, period=260, lmin=30, lmax=120):
    """Rain streaks tiled vertically with `period` so a stepped translate loops seamlessly."""
    d = []
    for _ in range(count):
        x = R.uniform(x0 - 80, x1 + 80); y = R.uniform(0, period); L = R.uniform(lmin, lmax)
        y -= period
        while y < (y1 - y0) + period:
            d.append(f'M{n(x)} {n(y0+y)}l{n(slant*L)} {n(L)}')
            y += period
    return ''.join(d)
