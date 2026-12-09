import math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ink import *
from lettering import contours, d_from

TITLE = 'protest-revolution'; NARR = 'im-fell-english-sc'; JP = 'dela-gothic-one'; JP2 = 'reggae-one'

FILTERS = '''
<filter id="rough" x="-4%" y="-4%" width="108%" height="108%"><feTurbulence type="fractalNoise" baseFrequency=".045" numOctaves="2" seed="7" result="t"/><feDisplacementMap in="SourceGraphic" in2="t" scale="8" xChannelSelector="R" yChannelSelector="G"/></filter>
<filter id="fine" x="-2%" y="-10%" width="104%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".12" numOctaves="2" seed="4" result="t"/><feDisplacementMap in="SourceGraphic" in2="t" scale="3.2" xChannelSelector="R" yChannelSelector="G"/></filter>
<filter id="brush" x="-6%" y="-12%" width="112%" height="124%"><feTurbulence type="fractalNoise" baseFrequency=".07" numOctaves="2" seed="11" result="t"/><feDisplacementMap in="SourceGraphic" in2="t" scale="10" xChannelSelector="R" yChannelSelector="G" result="d"/><feTurbulence type="fractalNoise" baseFrequency=".004 .2" numOctaves="2" seed="5" result="s"/><feColorMatrix in="s" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -14 0 0 0 4.05" result="gap"/><feComposite in="d" in2="gap" operator="out"/></filter>
<filter id="grainL" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="2"/><feColorMatrix type="matrix" values="0 0 0 0 .9 0 0 0 0 .88 0 0 0 0 .8 0 0 0 7 -4.55"/></filter>
<filter id="grainD" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".7" numOctaves="2" seed="9"/><feColorMatrix type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 6 -3.6"/></filter>
<pattern id="tone" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(38)"><circle cx="3.5" cy="3.5" r="1.7" fill="#e6e0cf"/></pattern>
<pattern id="toneK" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(52)"><circle cx="3" cy="3" r="1.5" fill="#070707"/></pattern>
<pattern id="xh" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(-33)"><path d="M0 2h9M0 6.5h9" stroke="#e6e0cf" stroke-width=".9"/><path d="M3 0v9" stroke="#e6e0cf" stroke-width=".6"/></pattern>
'''
TICK = .15
def anim(name, nt, frames, cls=None, extra=''):
    '''Stepped animation on the shared tick grid. frames: {tick: css}. Holds each frame until the next.'''
    ks = ''.join(f'{n(100*t/nt,3)}%{{{v}}}' for t, v in sorted(frames.items()))
    return f'@keyframes {name}{{{ks}}}.{cls or name}{{animation:{name} {n(nt*TICK,2)}s step-end infinite;{extra}}}'
def tr(x=0, y=0, r=0, s=None):
    return f'transform:translate({n(x)}px,{n(y)}px)' + (f' rotate({n(r)}deg)' if r else '') + (f' scale({s})' if s is not None else '')
FB = 'transform-box:fill-box;transform-origin:center'
BASECSS = ('.p{fill:#e6e0cf}.k{fill:#070707}.r{fill:#a3100c}.e{fill:#e6e0cf}'
  '.hs{fill:none;stroke:#e6e0cf}.hk{fill:none;stroke:#070707}'
  + anim('shake', 4, {0: tr(0, 0), 1: tr(5, -3, -1.2), 2: tr(-4, 3, .9), 3: tr(3, 4, -.6)}, 'sh', FB)
  + anim('fl3', 3, {0: 'opacity:1', 1: 'opacity:0'}, 'f1') + '.f2,.f3{animation:fl3 .45s step-end infinite}.f2{animation-delay:-.3s}.f3{animation-delay:-.15s}'
  + anim('fl6', 6, {0: 'opacity:1', 2: 'opacity:0'}, 'g1') + '.g2,.g3{animation:fl6 .9s step-end infinite}.g2{animation-delay:-.6s}.g3{animation-delay:-.3s}'
  + anim('jit', 4, {0: tr(0, 0), 2: tr(2, -2)}, 'jit'))


def text(s, fnt, size, x=0, y=0, anchor='start', subset='latin', cls='p', extra='', **kw):
    c, adv = contours(s, fnt, size, subset=subset, **kw)
    if kw.get('vertical'): ox = x; oy = y
    else: ox = x - (adv if anchor == 'end' else adv / 2 if anchor == 'middle' else 0); oy = y
    return f'<path class="{cls}" transform="translate({n(ox)} {n(oy)})" d="{d_from(c)}" {extra}/>', adv

_uid = [0]
def dual(s, fnt, size, under=28, rim=6, flt='brush', **kw):
    """Big display lettering: one outline, used twice (ink underlay + rough paper face). Returns (defs, svg, advance)."""
    c, adv = contours(s, fnt, size, **kw)
    _uid[0] += 1; i = f't{_uid[0]}'
    d = f'<path id="{i}" d="{d_from(c, 0 if size > 80 else 1)}"/>'
    g = ((f'<use href="#{i}" class="k" stroke="#070707" stroke-width="{under}" stroke-linejoin="round"/>' if under else '')
         + f'<g filter="url(#{flt})"><use href="#{i}" class="p" stroke="#e6e0cf" stroke-width="{rim}" stroke-linejoin="miter"/></g>')
    return d, g, adv

def jp(s, size, x, y, **kw):
    kw.setdefault('subset', 'japanese'); fnt = kw.pop('fnt', JP)
    return text(s, fnt, size, x, y, **kw)

def width(s, fnt, size, **kw):
    return contours(s, fnt, size, **kw)[1]

def caption(lines, x, y, size, R, pad=20, lead=1.18, anchor='start', rot=0, fnt=None, w=None):
    """Old-paper narration box with a hand-cut ink border. (x,y)=top-left of box."""
    fnt = fnt or NARR
    ws = [width(l, fnt, size, tracking=size * .03) for l in lines]
    bw = (w or max(ws)) + pad * 2; bh = size * lead * len(lines) + pad * 1.5
    box = rough_poly([(0, 0), (bw, 0), (bw, bh), (0, bh)], R, 1.6, 16)
    sh = rough_poly([(7, 8), (bw + 8, 7), (bw + 9, bh + 8), (6, bh + 9)], R, 1.6, 16)
    out = [f'<path class="k" d="{poly_d(sh)}"/><path class="p" d="{poly_d(box)}"/><path d="{poly_d(box)}" fill="none" stroke="#070707" stroke-width="3.2" stroke-linejoin="round"/>']
    for i, l in enumerate(lines):
        tx = pad if anchor == 'start' else bw / 2
        t, _ = text(l, fnt, size, tx, pad * .55 + size * (.82 + lead * i), 'start' if anchor == 'start' else 'middle', cls='k', tracking=size * .03, extra='stroke="#070707" stroke-width="1.1"')
        out.append(t)
    return f'<g transform="translate({n(x)} {n(y)}) rotate({rot})">{"".join(out)}</g>', bw, bh

def grain(clip='sheet'):
    return f'<g clip-path="url(#{clip})" pointer-events="none"><rect width="100%" height="100%" filter="url(#grainL)" opacity=".16"/><rect width="100%" height="100%" filter="url(#grainD)" opacity=".5"/></g>'

def page(H, R, body, css='', defs='', label='', top=False, bottom=False, grain_on=True):
    sd = sheet_d(H, R, top, bottom)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {n(H)}" width="100%" role="img" aria-label="{label}"><title>{label}</title>'
            f'<defs>{FILTERS}{defs}<clipPath id="sheet"><path d="{sd}"/></clipPath></defs>'
            f'<style>{BASECSS}{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'<path class="p" d="{sd}"/><g clip-path="url(#sheet)">{body}</g>{grain() if grain_on else ""}</svg>')

def panel(pts, R, amp=1.8):
    """Ink-black panel with a hand-ruled edge."""
    return poly_d(rough_poly(pts, R, amp, 18))

def write(name, s, outdir):
    import re
    s = re.sub(r'\n\s*', '', s)
    p = os.path.join(outdir, name); open(p, 'w', encoding='utf8').write(s)
    print(f'{name}: {len(s)/1024:.0f} KB')
