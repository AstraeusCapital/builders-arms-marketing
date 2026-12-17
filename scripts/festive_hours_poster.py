"""Festive opening hours poster. Usage: python festive_hours_poster.py  -> output/builders_arms_festive_hours_{feed,story}.jpg"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = os.path.join(ROOT, 'brand', 'fonts')
def F(n, s): return ImageFont.truetype(os.path.join(FD, n), s)
PLAYF = 'playfair-display-latin-600-italic.woff2'; BEBAS = 'bebas-neue-latin-400-normal.woff2'
BARLOW = 'barlow-condensed-latin-600-normal.woff2'; JOST = 'jost-latin-500-normal.woff2'
GOLD = (235, 194, 95); GOLD2 = (240, 180, 41); CREAM = (251, 246, 234); SOFT = (200, 190, 165)

HOURS = [
    ('CHRISTMAS EVE', 'Thursday 24 December', 'FROM 3PM', None),
    ('CHRISTMAS DAY', 'Friday 25 December', '11:30AM TO 4PM', 'Kitchen closed'),
    ('BOXING DAY', 'Saturday 26 December', 'FROM 1PM', None),
    ("NEW YEAR'S EVE", 'Thursday 31 December', 'FROM 3PM', None),
    ("NEW YEAR'S DAY", 'Friday 1 January', 'FROM 3PM', None),
]

def foil(size, draw_fn):
    """Render text mask with draw_fn, fill with a vertical gold foil gradient."""
    m = Image.new('L', size, 0); draw_fn(ImageDraw.Draw(m))
    h = size[1]; y = np.linspace(0, 1, h)[:, None]
    g = 0.5 + 0.5 * np.cos((y - 0.35) * 2.6 * math.pi)
    a = np.float32([255, 228, 150]); b = np.float32([196, 140, 40])
    rgb = (b + (a - b) * g[..., None]) * np.ones((1, size[0], 1))
    im = Image.fromarray(rgb.astype(np.uint8)).convert('RGBA'); im.putalpha(m); return im

def ctext(d, y, t, f, fill, W, track=0):
    ws = [d.textlength(c, font=f) for c in t]; x = (W - sum(ws) - track * (len(t) - 1)) / 2
    for c, w in zip(t, ws): d.text((x, y), c, font=f, fill=fill); x += w + track

def make(W, H, out):
    # deep navy background with a soft royal glow
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.32) / H) ** 2)
    g = np.clip(1 - r * 1.6, 0, 1)[..., None]
    bg = np.float32([4, 14, 46]) + (np.float32([16, 36, 104]) - np.float32([4, 14, 46])) * g ** 1.4
    img = Image.fromarray(bg.astype(np.uint8)).convert('RGBA')

    # gold sparkle / bokeh dust
    rng = np.random.default_rng(7); sp = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sp)
    for _ in range(int(W * H / 5200)):
        x, y = rng.uniform(0, W), rng.uniform(0, H); s = rng.choice([1, 1, 1.5, 2, 3])
        al = int(rng.uniform(40, 150) * (0.55 if 0.18 * H < y < 0.86 * H and 0.12 * W < x < 0.88 * W else 1))
        sd.ellipse([x - s, y - s, x + s, y + s], fill=(*GOLD, al))
    for _ in range(14):  # few soft bokeh orbs in corners
        x = rng.choice([rng.uniform(0, W * .2), rng.uniform(W * .8, W)]); y = rng.uniform(0, H); s = rng.uniform(10, 34)
        sd.ellipse([x - s, y - s, x + s, y + s], fill=(*GOLD, int(rng.uniform(18, 40))))
    img = Image.alpha_composite(img, sp.filter(ImageFilter.GaussianBlur(0.8)))

    d = ImageDraw.Draw(img)
    # double gold frame with corner diamonds
    for inset, wdt, al in ((34, 3, 255), (46, 1, 160)):
        d.rectangle([inset, inset, W - 1 - inset, H - 1 - inset], outline=(*GOLD, al), width=wdt)
    for cx, cy in ((40, 40), (W - 41, 40), (40, H - 41), (W - 41, H - 41)):
        d.polygon([(cx, cy - 12), (cx + 12, cy), (cx, cy + 12), (cx - 12, cy)], fill=GOLD)

    tall = H / W > 1.5
    y = 78 if not tall else 150
    mono = Image.open(os.path.join(ROOT, 'brand', 'B_monogram.png')).convert('RGBA')
    mw = 110 if not tall else 160; mono = mono.resize((mw, int(mw * mono.height / mono.width)), Image.LANCZOS)
    img.alpha_composite(mono, ((W - mw) // 2, y)); y += mono.height + 22

    ctext(d, y, "THE BUILDER'S ARMS", F(BARLOW, 34), GOLD, W, track=10); y += 50
    # headline: Festive (script, foil) + OPENING HOURS
    hf = F(PLAYF, 130 if not tall else 170)
    def hd(dd):
        tw = dd.textlength('Festive', font=hf); dd.text(((W - tw) / 2, 0), 'Festive', font=hf, fill=255)
    hl = foil((W, int(hf.size * 1.35)), hd)
    sh = Image.new('RGBA', hl.size, (0, 0, 0, 0)); sh.putalpha(hl.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v: v * 0.6))
    img.alpha_composite(sh, (0, y + 4)); img.alpha_composite(hl, (0, y)); y += int(hf.size * 1.12)
    ctext(d, y, 'OPENING HOURS', F(BEBAS, 80 if not tall else 104), CREAM, W, track=14); y += (80 if not tall else 104) + 22
    # ornament rule
    cx = W // 2
    d.line([(cx - 230, y), (cx - 22, y)], fill=GOLD, width=2); d.line([(cx + 22, y), (cx + 230, y)], fill=GOLD, width=2)
    d.polygon([(cx, y - 9), (cx + 9, y), (cx, y + 9), (cx - 9, y)], fill=GOLD); y += 40 if not tall else 60

    # rows
    L, R = 110, W - 110
    nf, df, tf = F(BEBAS, 56 if not tall else 66), F(PLAYF, 30 if not tall else 36), F(BEBAS, 54 if not tall else 62)
    rh = 126 if not tall else 168
    for i, (name, date, time, note) in enumerate(HOURS):
        d.text((L, y), name, font=nf, fill=CREAM)
        d.text((L + 2, y + nf.size * 0.98), date, font=df, fill=SOFT)
        tw = d.textlength(time, font=tf)
        tl = foil((int(tw) + 4, int(tf.size * 1.3)), lambda dd: dd.text((0, 0), time, font=tf, fill=255))
        ty = y + (6 if note else 22)
        img.alpha_composite(tl, (int(R - tw), int(ty)))
        if note:
            nt = F(JOST, 28 if not tall else 31); nw = d.textlength(note.upper(), font=nt) + 4 * len(note)
            ctx = R - nw; x = ctx
            for c in note.upper(): d.text((x, ty + tf.size + 2), c, font=nt, fill=(232, 120, 110)); x += d.textlength(c, font=nt) + 4
        y += rh
        if i < len(HOURS) - 1:
            d.line([(L, y - 12), (R, y - 12)], fill=(*GOLD, 70), width=1)

    # footer
    y = H - (172 if not tall else 300)
    d.line([(cx - 60, y), (cx + 60, y)], fill=GOLD, width=2); y += 30
    ctext(d, y, 'Come celebrate the season with us', F(PLAYF, 40 if not tall else 50), GOLD, W); y += 66 if not tall else 90
    ctext(d, y, '36 DERRY ST  ·  WOLVERHAMPTON  ·  01902 352027', F(BARLOW, 34 if not tall else 36), CREAM, W, track=4)
    if False:
        pl = Image.open(os.path.join(ROOT, 'brand', 'logo_plaque.png')).convert('RGBA')
        pw = 560; pl = pl.resize((pw, int(pw * pl.height / pl.width)), Image.LANCZOS)
        img.alpha_composite(pl, ((W - pw) // 2, y + 90))
    img.convert('RGB').save(out, quality=95)
    print('->', out)

os.makedirs(os.path.join(ROOT, 'output'), exist_ok=True)
make(1080, 1350, os.path.join(ROOT, 'output', 'builders_arms_festive_hours_feed.jpg'))
make(1080, 1920, os.path.join(ROOT, 'output', 'builders_arms_festive_hours_story.jpg'))
