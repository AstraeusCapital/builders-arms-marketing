"""Festive opening hours poster. python festive_hours_poster.py -> output/builders_arms_festive_hours_{feed,story}.jpg"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = os.path.join(ROOT, 'brand', 'fonts')
def F(n, s): return ImageFont.truetype(os.path.join(FD, n), s)
PLAYF = 'playfair-display-latin-600-italic.woff2'; BEBAS = 'bebas-neue-latin-400-normal.woff2'
BARLOW = 'barlow-condensed-latin-600-normal.woff2'; JOST = 'jost-latin-500-normal.woff2'
GOLD = (235, 194, 95); CREAM = (251, 246, 234); SOFT = (196, 188, 168); NAVY = np.float32([4, 14, 46])

HOURS = [
    ('CHRISTMAS EVE', 'Thursday 24 December', 'FROM 2PM', None),
    ('CHRISTMAS DAY', 'Friday 25 December', '11:30AM TO 4PM', 'Kitchen closed'),
    ('BOXING DAY', 'Saturday 26 December', 'FROM 1PM', None),
    ('BANK HOLIDAY', 'Monday 28 December', 'FROM 3PM', None),
    ("NEW YEAR'S EVE", 'Thursday 31 December', 'FROM 3PM', None),
    ("NEW YEAR'S DAY", 'Friday 1 January', 'FROM 3PM', None),
]

def foil(size, draw_fn):
    m = Image.new('L', size, 0); draw_fn(ImageDraw.Draw(m))
    y = np.linspace(0, 1, size[1])[:, None]
    g = 0.5 + 0.5 * np.cos((y - 0.35) * 2.6 * math.pi)
    a = np.float32([255, 230, 156]); b = np.float32([192, 136, 38])
    rgb = (b + (a - b) * g[..., None]) * np.ones((1, size[0], 1))
    im = Image.fromarray(rgb.astype(np.uint8)).convert('RGBA'); im.putalpha(m); return im

def foil_c(img, y, t, f, W, shadow=True):
    tw = ImageDraw.Draw(img).textlength(t, font=f)
    fl = foil((W, int(f.size * 1.35)), lambda dd: dd.text(((W - tw) / 2, 0), t, font=f, fill=255))
    if shadow:
        sh = Image.new('RGBA', fl.size, (0, 0, 0, 0)); sh.putalpha(fl.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v: v * 0.7))
        img.alpha_composite(sh, (0, y + 4))
    img.alpha_composite(fl, (0, y))

def ctext(d, y, t, f, fill, W, track=0):
    ws = [d.textlength(c, font=f) for c in t]; x = (W - sum(ws) - track * (len(t) - 1)) / 2
    for c, w in zip(t, ws): d.text((x, y), c, font=f, fill=fill); x += w + track

def make(W, H, out, k):
    tall = H / W > 1.5
    S = lambda feed, story: story if tall else feed
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.55) / H) ** 2)
    g = np.clip(1 - r * 1.5, 0, 1)[..., None] ** 1.4
    bg = NAVY + (np.float32([16, 36, 104]) - NAVY) * g

    # Christmas bar photo header, melting into navy
    hh = S(560, 820)
    ph = ImageOps.fit(Image.open(os.path.join(ROOT, 'assets', 'xmas_bar_still.jpg')).convert('RGB'), (W, hh), centering=(0.3, 0.35))
    ph = np.asarray(ph).astype(np.float32)
    lum = ph.mean(2, keepdims=True); ph = lum + (ph - lum) * 1.1
    ph = ph * 0.55 + NAVY * 0.45  # navy wash keeps it classy
    a = np.clip(1 - np.linspace(0, 1, hh) ** 1.3, 0, 1)[:, None, None] * 0.95
    a[:int(hh * 0.15)] = 0.95
    bg[:hh] = bg[:hh] * (1 - a) + ph * a
    img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')

    # falling gold snow / sparkle
    rng = np.random.default_rng(11); sp = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sp)
    for _ in range(int(W * H / 4200)):
        x, y = rng.uniform(0, W), rng.uniform(0, H); s = rng.choice([1, 1, 1.5, 2, 2.5, 3.5])
        inner = 0.1 * W < x < 0.9 * W and S(0.36, 0.33) * H < y < S(0.86, 0.84) * H
        al = int(rng.uniform(50, 170) * (0.35 if inner else 1))
        col = (*CREAM, al) if rng.random() < 0.5 else (*GOLD, al)
        sd.ellipse([x - s, y - s, x + s, y + s], fill=col)
    for _ in range(18):
        x = rng.choice([rng.uniform(0, W * .16), rng.uniform(W * .84, W)]); y = rng.uniform(0, H); s = rng.uniform(10, 36)
        sd.ellipse([x - s, y - s, x + s, y + s], fill=(*GOLD, int(rng.uniform(16, 36))))
    img = Image.alpha_composite(img, sp.filter(ImageFilter.GaussianBlur(0.7)))
    d = ImageDraw.Draw(img)

    # double gold frame, corner diamonds
    for inset, wdt, al in ((34, 3, 255), (46, 1, 150)):
        d.rectangle([inset, inset, W - 1 - inset, H - 1 - inset], outline=(*GOLD, al), width=wdt)
    for cx, cy in ((40, 40), (W - 41, 40), (40, H - 41), (W - 41, H - 41)):
        d.polygon([(cx, cy - 12), (cx + 12, cy), (cx, cy + 12), (cx - 12, cy)], fill=GOLD)

    y = S(72, 140)
    mono = Image.open(os.path.join(ROOT, 'brand', 'B_monogram.png')).convert('RGBA')
    mw = S(104, 150); mono = mono.resize((mw, int(mw * mono.height / mono.width)), Image.LANCZOS)
    glow = Image.new('RGBA', mono.size, (0, 0, 0, 0)); glow.putalpha(mono.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * .8))
    img.alpha_composite(glow, ((W - mw) // 2, y + 3)); img.alpha_composite(mono, ((W - mw) // 2, y)); y += mono.height + 16
    ctext(d, y, "THE BUILDER'S ARMS", F(BARLOW, S(32, 38)), GOLD, W, track=10); y += S(52, 70)
    hf = F(PLAYF, S(124, 170)); foil_c(img, y, 'Festive', hf, W); y += int(hf.size * 1.1)
    of = F(BEBAS, S(74, 100)); ctext(d, y, 'OPENING HOURS', of, CREAM, W, track=14); y += of.size + S(16, 26)
    cx = W // 2
    d.line([(cx - 220, y), (cx - 22, y)], fill=GOLD, width=2); d.line([(cx + 22, y), (cx + 220, y)], fill=GOLD, width=2)
    d.polygon([(cx, y - 9), (cx + 9, y), (cx, y + 9), (cx - 9, y)], fill=GOLD); y += S(34, 56)

    # hours rows on a soft glass card
    L, R = 108, W - 108; rh = S(100, 138)
    card = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle([L - 34, y - 18, R + 34, y + rh * len(HOURS) + 2], radius=26, fill=(2, 8, 30, 120), outline=(*GOLD, 90), width=1)
    img.alpha_composite(card); d = ImageDraw.Draw(img)
    nf, df, tf = F(BEBAS, S(50, 64)), F(PLAYF, S(27, 35)), F(BEBAS, S(50, 62))
    for i, (name, date, time, note) in enumerate(HOURS):
        d.text((L, y), name, font=nf, fill=CREAM)
        d.text((L + 2, y + nf.size * 0.96), date, font=df, fill=SOFT)
        tw = d.textlength(time, font=tf); ty = y + (2 if note else S(14, 18))
        img.alpha_composite(foil((int(tw) + 4, int(tf.size * 1.3)), lambda dd: dd.text((0, 0), time, font=tf, fill=255)), (int(R - tw), int(ty)))
        if note:
            nt = F(JOST, S(24, 30)); t = note.upper(); w = d.textlength(t, font=nt) + 4 * (len(t) - 1); x = R - w
            for c in t: d.text((x, ty + tf.size + 2), c, font=nt, fill=(236, 128, 116)); x += d.textlength(c, font=nt) + 4
        y += rh
        if i < len(HOURS) - 1: d.line([(L, y - 12), (R, y - 12)], fill=(*GOLD, 60), width=1)

    # Christmas wish + footer
    y = H - S(198, 320)
    foil_c(img, y, 'Wishing you a Merry Christmas', F(PLAYF, S(56, 66)), W); y += S(70, 90)
    ctext(d, y, 'and a Happy New Year', F(PLAYF, S(32, 40)), CREAM, W); y += S(56, 80)
    ctext(d, y, '36 DERRY ST  ·  WOLVERHAMPTON  ·  01902 352027', F(BARLOW, S(30, 36)), GOLD, W, track=4)
    img.convert('RGB').save(out, quality=95); print('->', out)

os.makedirs(os.path.join(ROOT, 'output'), exist_ok=True)
make(1080, 1350, os.path.join(ROOT, 'output', 'builders_arms_festive_hours_feed.jpg'), 0)
make(1080, 1920, os.path.join(ROOT, 'output', 'builders_arms_festive_hours_story.jpg'), 1)
