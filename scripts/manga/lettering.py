"""Text -> outline paths from open-licensed fonts (fontTools)."""
import os, glob
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
_cache = {}
def font(name, subset='latin', weight=400):
    key = (name, subset, weight)
    if key not in _cache:
        p = os.path.join(FD, name, 'files', f'{name}-{subset}-{weight}-normal.woff')
        f = TTFont(p)
        _cache[key] = (f, f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm)
    return _cache[key]
def contours(text, name, size, subset='latin', weight=400, tracking=0, vertical=False, line=1.0):
    """Returns (list of contours, advance). Each contour: list of segments
    ('M',(x,y)) ('L',(x,y)) ('Q',(cx,cy),(x,y)) ('C',c1,c2,(x,y)), closed. y down."""
    f, gs, cmap, upm = font(name, subset, weight)
    s = size / upm
    out = []; pen_x = 0; pen_y = 0
    for ch in text:
        if ch == ' ':
            if vertical: pen_y += size * 0.45
            else: pen_x += size * 0.32 + tracking
            continue
        gn = cmap.get(ord(ch))
        if gn is None: raise KeyError(f'{name} lacks {ch!r}')
        rp = DecomposingRecordingPen(gs); gs[gn].draw(rp)
        adv = gs[gn].width * s
        ox, oy = (pen_x, pen_y)
        if vertical: ox = -adv / 2; oy = pen_y + size * 0.88
        cur = None
        T = lambda p: (ox + p[0] * s, oy - p[1] * s)
        for op, args in rp.value:
            if op == 'moveTo': cur = [('M', T(args[0]))]; out.append(cur)
            elif op == 'lineTo': cur.append(('L', T(args[0])))
            elif op == 'qCurveTo':
                pts = list(args)
                # TrueType implied on-curve points
                for i in range(len(pts) - 1):
                    c = pts[i]
                    if i < len(pts) - 2:
                        n = pts[i + 1]; e = ((c[0] + n[0]) / 2, (c[1] + n[1]) / 2)
                    else: e = pts[-1]
                    cur.append(('Q', T(c), T(e)))
            elif op == 'curveTo':
                cur.append(('C', T(args[0]), T(args[1]), T(args[2])))
        if vertical: pen_y += size * line + tracking
        else: pen_x += adv + tracking
    return out, (pen_y if vertical else pen_x - tracking)
def d_from(conts, prec=1):
    f = lambda v: (f'{v:.{prec}f}'.rstrip('0').rstrip('.') if prec else str(int(round(v))))
    parts = []
    for c in conts:
        for seg in c:
            parts.append(seg[0] + ' '.join(f(p[0]) + ' ' + f(p[1]) for p in seg[1:]))
        parts.append('Z')
    return ''.join(parts)
def text_d(text, name, size, **kw):
    c, adv = contours(text, name, size, **kw)
    return d_from(c), adv
