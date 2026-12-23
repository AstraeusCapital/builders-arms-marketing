"""Christmas-only decorations for The Builder's Arms site: garland, baubles, bows, bokeh, intro.
Everything is inline SVG/CSS so it costs no extra downloads."""
import random

GOLD = ('#fff3c4', '#e6bd6a', '#c9921a', '#8a6410')

def defs():
    """Gradients and symbols shared by every decoration. Goes inside the page's sprite <svg>."""
    return '''
<linearGradient id="g-gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff3c4"/><stop offset=".35" stop-color="#e6bd6a"/><stop offset=".6" stop-color="#c9921a"/><stop offset="1" stop-color="#7a560c"/></linearGradient>
<linearGradient id="g-cap" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8a6410"/><stop offset=".45" stop-color="#fff0bd"/><stop offset=".7" stop-color="#c9921a"/><stop offset="1" stop-color="#6e4e0c"/></linearGradient>
<radialGradient id="g-claret" cx="36%" cy="34%" r="70%"><stop offset="0" stop-color="#ff9aa8"/><stop offset=".16" stop-color="#d0304a"/><stop offset=".55" stop-color="#7c1124"/><stop offset="1" stop-color="#2e040c"/></radialGradient>
<radialGradient id="g-goldball" cx="36%" cy="34%" r="70%"><stop offset="0" stop-color="#fffbe6"/><stop offset=".18" stop-color="#f1cf7a"/><stop offset=".55" stop-color="#b8841a"/><stop offset="1" stop-color="#4a3305"/></radialGradient>
<radialGradient id="g-emerald" cx="36%" cy="34%" r="70%"><stop offset="0" stop-color="#9ff0c6"/><stop offset=".18" stop-color="#2f9a68"/><stop offset=".55" stop-color="#0f4a32"/><stop offset="1" stop-color="#03170e"/></radialGradient>
<radialGradient id="g-glow"><stop offset="0" stop-color="#fffbe8"/><stop offset=".28" stop-color="#ffe08a" stop-opacity=".9"/><stop offset="1" stop-color="#ffcf5a" stop-opacity="0"/></radialGradient>
<linearGradient id="g-ribbon" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c22a40"/><stop offset=".55" stop-color="#8c1428"/><stop offset="1" stop-color="#560817"/></linearGradient>
''' + ''.join(_bauble(k) for k in ('claret', 'goldball', 'emerald')) + _bow() + _corner() + _star()

def _bauble(kind):
    band = '#f6dc94' if kind != 'goldball' else '#7a1022'
    return f'''<symbol id="bb-{kind}" viewBox="0 0 100 128">
<path d="M50 0V18" stroke="url(#g-gold)" stroke-width="1.4"/>
<path d="M43 18a7 7 0 0 1 14 0" fill="none" stroke="url(#g-cap)" stroke-width="3"/>
<rect x="36" y="20" width="28" height="13" rx="2.5" fill="url(#g-cap)"/>
<path d="M36 24h28M36 28h28" stroke="#6e4e0c" stroke-width=".7" opacity=".7"/>
<circle cx="50" cy="78" r="47" fill="url(#g-{kind})"/>
<path d="M5 72c14 9 76 9 90 0" fill="none" stroke="{band}" stroke-width="2.4" opacity=".95"/>
<path d="M4 84c15 10 77 10 92 0" fill="none" stroke="{band}" stroke-width="1" opacity=".75"/>
<g fill="{band}" opacity=".95"><circle cx="20" cy="82" r="1.8"/><circle cx="35" cy="85" r="1.8"/><circle cx="50" cy="86" r="2.2"/><circle cx="65" cy="85" r="1.8"/><circle cx="80" cy="82" r="1.8"/></g>
<path d="M50 40l3 8 8 3-8 3-3 8-3-8-8-3 8-3z" fill="{band}" opacity=".9"/>
<path d="M50 96l2.4 6 6 2.4-6 2.4-2.4 6-2.4-6-6-2.4 6-2.4z" fill="{band}" opacity=".75"/>
<ellipse cx="32" cy="58" rx="13" ry="7" fill="#fff" opacity=".32" transform="rotate(-38 32 58)"/>
<circle cx="25" cy="70" r="2.4" fill="#fff" opacity=".5"/>
</symbol>'''

def _bow():
    return '''<symbol id="bow" viewBox="0 0 80 64">
<path d="M37 26L22 60l7-2 4 6 6-34z" fill="url(#g-ribbon)" stroke="#e6bd6a" stroke-width=".9"/>
<path d="M43 26l15 34-7-2-4 6-6-34z" fill="url(#g-ribbon)" stroke="#e6bd6a" stroke-width=".9"/>
<path d="M40 24C28 6 4 4 5 18c1 13 22 14 35 6z" fill="url(#g-ribbon)" stroke="#e6bd6a" stroke-width="1"/>
<path d="M40 24C52 6 76 4 75 18c-1 13-22 14-35 6z" fill="url(#g-ribbon)" stroke="#e6bd6a" stroke-width="1"/>
<path d="M36 22C28 13 14 11 11 17M44 22c8-9 22-11 25-5" fill="none" stroke="#3e0510" stroke-width="1.2" opacity=".5"/>
<ellipse cx="40" cy="24" rx="6.5" ry="6" fill="url(#g-ribbon)" stroke="#e6bd6a" stroke-width="1"/>
</symbol>'''

def _corner():
    # filigree corner used on the invitation card and the menu frame
    return '''<symbol id="corner" viewBox="0 0 80 80">
<g fill="none" stroke="url(#g-gold)" stroke-width="1.3" stroke-linecap="round">
<path d="M3 77V28C3 14 14 3 28 3h49"/>
<path d="M10 77V31c0-12 9-21 21-21h46"/>
<path d="M18 46c0-16 12-28 28-28"/>
<path d="M18 46c-4-6-2-13 4-15 5-2 9 2 8 7-1 4-6 5-8 2"/>
<path d="M46 18c-6-4-13-2-15 4-2 5 2 9 7 8 4-1 5-6 2-8"/>
</g>
<path d="M22 22l3 6 6 3-6 3-3 6-3-6-6-3 6-3z" fill="url(#g-gold)"/>
</symbol>'''

def _star():
    return '<symbol id="spark" viewBox="0 0 20 20"><path d="M10 0l2 8 8 2-8 2-2 8-2-8-8-2 8-2z" fill="currentColor"/></symbol>'

def _qpt(p0, p1, p2, t):
    a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
    return a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]

def garland(cls='garland', width=1600, swag=400, dip=56, seed=7, baubles=True):
    """A lush pine garland in swags, with warm fairy lights, claret bows at each peak and baubles in each dip."""
    rnd = random.Random(seed)
    top = 16
    rope = f'M-20 {top}'
    segs = []
    for x0 in range(0, width, swag):
        p0, p1, p2 = (x0, top), (x0 + swag / 2, top + 2 * dip), (x0 + swag, top)
        rope += f' Q{p1[0]:.0f} {p1[1]:.0f} {p2[0]:.0f} {p2[1]:.0f}'
        segs.append((p0, p1, p2))
    rope += f' L{width + 20} {top}'
    # bristles: layered dashed strokes give a needle texture without thousands of nodes
    layers = [('#03130b', 46, '1.6 2', 0, 1), ('#082a1a', 40, '1.4 2.3', .9, -3), ('#0f3f28', 33, '1.3 2.6', 1.7, 3),
              ('#185638', 25, '1.2 2.9', .4, -2), ('#23694a', 17, '1 3.2', 2.2, 2), ('#36885e', 9, '.9 3.8', 1.3, 0)]
    g = ''.join(f'<path d="{rope}" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="{da}" stroke-dashoffset="{off}" transform="translate(0 {dy})"/>'
                for c, w, da, off, dy in layers)
    # a few frosted tips for depth
    g += f'<path d="{rope}" fill="none" stroke="#d8efe2" stroke-width="34" stroke-dasharray=".6 8" stroke-dashoffset="3" opacity=".2"/>'
    lights, balls, bows = '', '', ''
    n = 0
    for p0, p1, p2 in segs:
        for i in range(1, 12):
            t = i / 12 + rnd.uniform(-.02, .02)
            x, y = _qpt(p0, p1, p2, t)
            y += rnd.uniform(-12, 12)
            lights += f'<g class="fl f{n % 4}"><circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="url(#g-glow)"/><circle cx="{x:.1f}" cy="{y:.1f}" r="1.7" fill="#fffdf2"/></g>'
            n += 1
        if baubles:
            mx, my = _qpt(p0, p1, p2, .5)
            kind = ('claret', 'goldball', 'emerald')[segs.index((p0, p1, p2)) % 3]
            balls += f'<use href="#bb-{kind}" x="{mx - 18:.0f}" y="{my + 4:.0f}" width="36" height="46"/>'
        bows += f'<use href="#bow" x="{p0[0] - 28:.0f}" y="{top - 16:.0f}" width="56" height="45"/>'
    bows += f'<use href="#bow" x="{width - 28}" y="{top - 16}" width="56" height="45"/>'
    h = top + dip + 56
    return (f'<div class="{cls}" aria-hidden="true"><svg viewBox="0 0 {width} {h}" preserveAspectRatio="xMidYMin slice">'
            f'<g class="boughs">{g}</g><g class="lights-g">{lights}</g>{balls}{bows}</svg></div>')

def hanging_baubles(mobile=False):
    """Large ornaments hanging into the hero on gold threads, gently swaying. Phones get a smaller set of three."""
    items = ([('goldball', 22, 46, 40, .6), ('claret', 4, 96, 54, 0), ('emerald', 13, 18, 34, 1.3)] if mobile else
             [('claret', 6, 70, 96, 0), ('goldball', 14, 190, 72, 1.4), ('emerald', 22, 40, 58, .7), ('claret', 30, 140, 46, 2.1)])
    out = ''
    for kind, right, length, size, delay in items:
        out += (f'<div class="hang" style="--r:{right}%;--len:{length}px;--s:{size}px;--d:{delay}s">'
                f'<i class="thread"></i><svg viewBox="0 0 100 128"><use href="#bb-{kind}"/></svg></div>')
    return f'<div class="hangers{" hangers-m" if mobile else ""}" aria-hidden="true">{out}</div>'

def bokeh(n=16, seed=3):
    rnd = random.Random(seed)
    s = ''
    for _ in range(n):
        size = rnd.randint(14, 70)
        s += (f'<i style="left:{rnd.uniform(0, 100):.1f}%;top:{rnd.uniform(5, 95):.1f}%;width:{size}px;height:{size}px;'
              f'--o:{rnd.uniform(.18, .55):.2f};animation-delay:-{rnd.uniform(0, 14):.1f}s;animation-duration:{rnd.uniform(12, 22):.1f}s"></i>')
    return f'<div class="bokeh" aria-hidden="true">{s}</div>'

def intro():
    return '''<div id="intro" aria-hidden="true">
  <div class="curtain cl"></div><div class="curtain cr"></div>
  <div class="intro-c">
    <div class="intro-mark"><svg class="intro-ring" viewBox="0 0 200 200"><circle cx="100" cy="100" r="96" fill="none" stroke="url(#g-gold)" stroke-width="1.6"/><circle cx="100" cy="100" r="89" fill="none" stroke="url(#g-gold)" stroke-width=".8"/></svg>
    <img src="assets/logo_b.png" alt="" width="110" height="110"></div>
    <p class="intro-script" data-ny="Happy New Year">Merry Christmas</p>
    <p class="intro-name">The Builder's Arms</p>
  </div>
  <button class="intro-skip" type="button" tabindex="-1">Skip</button>
</div>'''

FLOURISH = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 240 24'%3E%3Cg fill='none' stroke='%23c9921a' stroke-width='1.1'%3E"
            "%3Cpath d='M4 12h86M150 12h86'/%3E%3Cpath d='M90 12c6-7 12-7 16 0M150 12c-6-7-12-7-16 0' /%3E%3C/g%3E%3Cg fill='%23c9921a'%3E"
            "%3Cpath d='M98 12l4-3 4 3-4 3z'/%3E%3Cpath d='M134 12l4-3 4 3-4 3z'/%3E%3Cpath d='M120 1l3 8 8 3-8 3-3 8-3-8-8-3 8-3z'/%3E"
            "%3Ccircle cx='4' cy='12' r='1.6'/%3E%3Ccircle cx='236' cy='12' r='1.6'/%3E%3C/g%3E%3C/svg%3E")

def _data_svg(svg):
    return 'data:image/svg+xml,' + svg.replace('<', '%3C').replace('>', '%3E').replace('#', '%23').replace('"', "'")

def trellis(colour, line_op, fill_op):
    return _data_svg(f'<svg xmlns="http://www.w3.org/2000/svg" width="72" height="72" viewBox="0 0 72 72">'
        f'<path d="M36 0L72 36L36 72L0 36Z" fill="none" stroke="{colour}" stroke-opacity="{line_op}" stroke-width=".7"/>'
        f'<g fill="{colour}" fill-opacity="{fill_op}"><path d="M36 27c3 3 3 15 0 18-3-3-3-15 0-18z"/><path d="M27 36c3-3 15-3 18 0-3 3-15 3-18 0z"/>'
        f'<circle cx="0" cy="0" r="1.6"/><circle cx="72" cy="0" r="1.6"/><circle cx="0" cy="72" r="1.6"/><circle cx="72" cy="72" r="1.6"/></g></svg>')

def corners_css():
    """Four gold filigree corners as CSS background layers, for the framed menu card."""
    body = ('<g fill="none" stroke="#c9921a" stroke-width="1.3" stroke-linecap="round"><path d="M3 77V28C3 14 14 3 28 3h49"/>'
            '<path d="M10 77V31c0-12 9-21 21-21h46"/><path d="M18 46c0-16 12-28 28-28"/><path d="M18 46c-4-6-2-13 4-15 5-2 9 2 8 7-1 4-6 5-8 2"/>'
            '<path d="M46 18c-6-4-13-2-15 4-2 5 2 9 7 8 4-1 5-6 2-8"/></g><path d="M22 22l3 6 6 3-6 3-3 6-3-6-6-3 6-3z" fill="#c9921a"/>')
    tf = {'tl': '', 'tr': 'translate(80 0) scale(-1 1)', 'bl': 'translate(0 80) scale(1 -1)', 'br': 'translate(80 80) scale(-1 -1)'}
    pos = {'tl': 'top 14px left 14px', 'tr': 'top 14px right 14px', 'bl': 'bottom 14px left 14px', 'br': 'bottom 14px right 14px'}
    layers = []
    for k in ('tl', 'tr', 'bl', 'br'):
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80"><g transform="{tf[k]}">{body}</g></svg>'
        layers.append(f'url("{_data_svg(svg)}") {pos[k]}/54px no-repeat')
    return ','.join(layers)

def apply_css(css):
    return (css.replace('FLOURISH_URL', FLOURISH).replace('TRELLIS_DARK', trellis('#e6bd6a', .05, .055))
               .replace('TRELLIS_LIGHT', trellis('#8a6410', .045, .04)).replace('CORNERS', corners_css()))

def invite_corners():
    return ''.join(f'<svg class="cn {k}" viewBox="0 0 80 80" aria-hidden="true"><use href="#corner"/></svg>' for k in ('tl', 'tr', 'bl', 'br'))
