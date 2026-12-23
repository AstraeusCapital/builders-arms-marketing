"""Festive opening hours poster. python festive_hours_poster.py -> output/builders_arms_festive_hours_{feed,story}.jpg
Edit HOURS and re-run. Background scene is assets/ai/festive_navy_gold_bg.png (no text in it); all wording is typeset here."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = 1080
def F(n, s): return ImageFont.truetype(os.path.join(ROOT, 'brand', 'fonts', n), s)
PLAYF = 'playfair-display-latin-600-italic.woff2'; BEBAS = 'bebas-neue-latin-400-normal.woff2'; BARLOW = 'barlow-condensed-latin-600-normal.woff2'
GOLD = (240, 202, 110); CREAM = (255, 248, 232); SOFT = (214, 207, 190)
HOURS = [
    ('CHRISTMAS EVE', 'THURSDAY 24 DECEMBER', 'FROM 2PM', None),
    ('CHRISTMAS DAY', 'FRIDAY 25 DECEMBER', '11:30AM TO 4PM', 'KITCHEN CLOSED'),
    ('BOXING DAY', 'SATURDAY 26 DECEMBER', 'FROM 12PM', None),
    ('BANK HOLIDAY', 'MONDAY 28 DECEMBER', 'FROM 2PM', None),
    ("NEW YEAR'S EVE", 'THURSDAY 31 DECEMBER', 'FROM 3PM', None),
    ("NEW YEAR'S DAY", 'FRIDAY 1 JANUARY', 'FROM 3PM', None),
]
def width(t, f, tr=0): return sum(f.getlength(c) for c in t) + tr * (len(t) - 1) if tr else f.getlength(t)
def put(im, t, f, y, fill=CREAM, x=None, right=None, tr=0, foil=False, shadow=.7):
    """Draws with y = top of the capitals. Returns the bottom of the capitals."""
    w = width(t, f, tr); x = right - w if right is not None else (W - w) / 2 if x is None else x
    top, bot = f.getbbox('H')[1], f.getbbox('H')[3]; m = Image.new('L', im.size); d = ImageDraw.Draw(m)
    if tr:
        cx = x
        for c in t: d.text((cx, y - top), c, font=f, fill=255); cx += f.getlength(c) + tr
    else: d.text((x, y - top), t, font=f, fill=255)
    if shadow:
        sh = m.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * shadow)); im.paste((1, 5, 20), (0, 0), sh)
    if foil:
        h = bot - top; s = np.clip((np.arange(im.height) - y) / h, 0, 1)
        g = np.stack([np.interp(s, [0, .42, .55, 1], c) for c in ([255, 250, 214, 246], [236, 214, 158, 205], [176, 132, 62, 112])], 1)
        im.paste(Image.fromarray(np.repeat(g[:, None], W, 1).astype(np.uint8)), (0, 0), m)
    else: im.paste(fill, (0, 0), m)
    return y + bot - top
def rule(im, y, x0, x1, a=110):
    s = np.zeros((im.height, W), np.uint8); t = np.linspace(-1, 1, x1 - x0); s[y:y + 2, x0:x1] = (a * (1 - np.abs(t) ** 4)).astype(np.uint8)
    im.paste(GOLD, (0, 0), Image.fromarray(s))
def scene(H, cut_top, cut_bot):
    src = Image.open(os.path.join(ROOT, 'assets', 'ai', 'festive_navy_gold_bg.png')).convert('RGB')
    src = np.asarray(src.resize((W, round(src.height * W / src.width)), Image.LANCZOS)).astype(np.float32); h = src.shape[0]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.exp(-(((xx - W / 2) / 480) ** 2 + ((yy - H * .5) / (H * .36)) ** 2))[..., None]
    im = np.float32([5, 14, 44]) + np.float32([9, 22, 62]) * g
    def lay(part, y0, a):
        nonlocal im; im[y0:y0 + len(part)] = im[y0:y0 + len(part)] * (1 - a) + part * a
    top = src[cut_top:600]; n = len(top); lay(top, 0, np.clip((n - np.arange(n)) / 200, 0, 1)[:, None, None])
    bot = src[1280:h - cut_bot]; n = len(bot); r = np.arange(n); lay(bot, H - n, np.clip(r / 230, 0, 1)[:, None, None])
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
def make(name, H, cut_top, cut_bot, y, plaque, title, wish, rows, rh, nm, dt, tm, L, addr):
    im = scene(H, cut_top, cut_bot); R = W - L
    p = Image.open(os.path.join(ROOT, 'brand', 'logo_plaque.png')).convert('RGBA'); p = p.resize((plaque, round(plaque * p.height / p.width)), Image.LANCZOS)
    im.paste(p, ((W - plaque) // 2, y), p)
    put(im, 'Festive Hours', F(PLAYF, title[1]), title[0], foil=True); put(im, 'Wishing you a very Merry Christmas', F(PLAYF, wish[1]), wish[0])
    for i, (n, d, t, note) in enumerate(HOURS):
        y0 = rows + i * rh; rule(im, y0, L - 20, R + 20)
        fn, fd, ft = F(BEBAS, nm), F(BARLOW, dt), F(BEBAS, tm); hn = nm * .7; hd = dt * .7; gap = 13
        t0 = y0 + (rh - hn - gap - hd) / 2 + 1; put(im, n, fn, round(t0), x=L); put(im, d, fd, round(t0 + hn + gap), SOFT, x=L + 2, tr=2)
        if note: put(im, t, ft, round(t0), right=R, foil=True); put(im, note, fd, round(t0 + hn + gap), (255, 158, 140), right=R, tr=2)
        else: put(im, t, ft, round(y0 + (rh - tm * .7) / 2 + 1), right=R, foil=True)
    rule(im, rows + len(HOURS) * rh, L - 20, R + 20)
    for t, yy, s in addr: put(im, t, F(BARLOW, s), yy, GOLD, tr=4)
    im.save(os.path.join(ROOT, 'output', f'builders_arms_festive_hours_{name}.jpg'), quality=96, subsampling=0)
if __name__ == '__main__':
    make('story', 1920, 0, 15, 408, 560, (560, 158), (735, 50), 820, 112, 66, 31, 66, 130, [('36 DERRY ST, WOLVERHAMPTON', 1520, 34), ('01902 352027', 1562, 34)])
    make('feed', 1350, 152, 172, 244, 430, (358, 128), (494, 43), 556, 92, 56, 27, 56, 140, [('36 DERRY ST, WOLVERHAMPTON  ·  01902 352027', 1128, 28)])
