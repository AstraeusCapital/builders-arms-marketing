"""£30 food & drinks vouchers, 4 per A4 at 300dpi with cut lines.
python gift_vouchers_a4.py -> output/builders_arms_30_vouchers_A4.pdf (+ .png)"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = os.path.join(ROOT, 'brand', 'fonts'); A = os.path.join(ROOT, 'assets')
def F(n, s): return ImageFont.truetype(os.path.join(FD, n), s)
PLAYF = 'playfair-display-latin-600-italic.woff2'; BEBAS = 'bebas-neue-latin-400-normal.woff2'
BARLOW = 'barlow-condensed-latin-600-normal.woff2'; JOST = 'jost-latin-500-normal.woff2'
GOLD = (235, 194, 95); CREAM = (251, 246, 234); SOFT = (196, 188, 168)
NAVY = np.float32([4, 14, 46]); NAVY2 = np.float32([14, 32, 94])

PW, PH = 2480, 3508            # A4 @ 300dpi
M = 110                          # page margin
VW = PW - 2 * M                  # voucher width
VH = 790                         # voucher height
GAP = 56                         # gap between vouchers (cut lines sit at voucher edges)
PHOTOS = [('mixy.jpg', (0.5, 0.5)), ('IMG_0970.jpeg', (0.5, 0.45)),
          ('IMG_0586.jpeg', (0.5, 0.5)), ('WhatsApp_Image_2024-04-03_at_11.58.08_c012a260.jpg', (0.5, 0.55))]

def foil(size, fn):
    m = Image.new('L', size, 0); fn(ImageDraw.Draw(m))
    y = np.linspace(0, 1, size[1])[:, None]; g = 0.5 + 0.5 * np.cos((y - 0.35) * 2.6 * math.pi)
    a = np.float32([255, 232, 160]); b = np.float32([188, 132, 36])
    im = Image.fromarray(((b + (a - b) * g[..., None]) * np.ones((1, size[0], 1))).astype(np.uint8)).convert('RGBA')
    im.putalpha(m); return im

def foil_at(img, x, y, t, f, anchor_center=None):
    d = ImageDraw.Draw(img); tw = d.textlength(t, font=f); bb = d.textbbox((0, 0), t, font=f)
    if anchor_center is not None: x = anchor_center - tw / 2
    fl = foil((int(tw) + 20, bb[3] + 20), lambda dd: dd.text((0, 0), t, font=f, fill=255))
    sh = Image.new('RGBA', fl.size, (0, 0, 0, 0)); sh.putalpha(fl.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * .6))
    img.alpha_composite(sh, (int(x), int(y) + 6)); img.alpha_composite(fl, (int(x), int(y)))

def ctext(d, cx, y, t, f, fill, track=0):
    ws = [d.textlength(c, font=f) for c in t]; x = cx - (sum(ws) + track * (len(t) - 1)) / 2
    for c, w in zip(t, ws): d.text((x, y), c, font=f, fill=fill); x += w + track

mono = Image.open(os.path.join(ROOT, 'brand', 'B_monogram.png')).convert('RGBA')

def voucher(photo, centering, serial):
    W, H = VW, VH; stub = 430; pw = 760         # stub width, photo width
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.clip(1 - np.sqrt(((xx - W * 0.45) / W) ** 2 + ((yy - H / 2) / H) ** 2 * 0.5) * 1.7, 0, 1)[..., None] ** 1.3
    bg = NAVY + (NAVY2 - NAVY) * g
    img = Image.fromarray(bg.astype(np.uint8)).convert('RGBA')
    # photo on the right, melting into navy
    ph = np.asarray(ImageOps.fit(ImageOps.exif_transpose(Image.open(os.path.join(A, photo))).convert('RGB'), (pw, H), Image.LANCZOS, centering=centering)).astype(np.float32)
    fe = 260; a = np.ones((1, pw, 1), np.float32); a[0, :fe, 0] = np.linspace(0, 1, fe) ** 1.6
    base = np.asarray(img.convert('RGB')).astype(np.float32)
    base[:, W - pw:] = base[:, W - pw:] * (1 - a) + ph * a
    img = Image.fromarray(base.astype(np.uint8)).convert('RGBA')
    # gold dust
    rng = np.random.default_rng(len(photo)); sp = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sp)
    for _ in range(260):
        x, y = rng.uniform(0, W - pw + 80), rng.uniform(0, H); s = rng.choice([1.5, 2, 2.5, 3.5])
        sd.ellipse([x - s, y - s, x + s, y + s], fill=(*GOLD, int(rng.uniform(30, 110))))
    img = Image.alpha_composite(img, sp.filter(ImageFilter.GaussianBlur(1)))
    d = ImageDraw.Draw(img)
    # inner gold frame
    d.rectangle([26, 26, W - 27, H - 27], outline=GOLD, width=4)
    d.rectangle([40, 40, W - 41, H - 41], outline=(*GOLD, 140), width=2)
    # stub: perforation + notches
    d.line([(stub, 60), (stub, H - 60)], fill=None)
    for y in range(70, H - 70, 34): d.line([(stub, y), (stub, y + 18)], fill=(*GOLD, 220), width=4)
    # stub content
    mw = 150; mo = mono.resize((mw, int(mw * mono.height / mono.width)), Image.LANCZOS)
    img.alpha_composite(mo, ((stub - mw) // 2, 70))
    y0 = 70 + mo.height + 18
    ctext(d, stub / 2, y0, 'GIFT VOUCHER', F(BARLOW, 42), GOLD, track=8)
    foil_at(img, 0, y0 + 62, serial, F(BEBAS, 76), anchor_center=stub / 2); d = ImageDraw.Draw(img)
    lab = F(BARLOW, 30); yb = y0 + 170
    d.text((76, yb - 10), 'DATE ISSUED', font=lab, fill=SOFT); d.text((76, yb + 80), 'Valid for 12 months from issue', font=F(PLAYF, 22), fill=GOLD); d.line([(76, yb + 74), (stub - 64, yb + 74)], fill=(*GOLD, 200), width=2)
    yb += 128; d.text((76, yb), 'AUTHORISED SIGN / STAMP', font=F(BARLOW, 26), fill=SOFT)
    d.rounded_rectangle([76, yb + 40, stub - 64, H - 74], radius=12, outline=(*GOLD, 200), width=2)
    # main panel
    cx = stub + (W - pw - stub) / 2 + 20
    ctext(d, cx, 92, "THE BUILDER'S ARMS", F(BARLOW, 52), GOLD, track=14)
    foil_at(img, 0, 150, 'Gift Voucher', F(PLAYF, 140), anchor_center=cx)
    f30 = F(BEBAS, 300); foil_at(img, 0, 300, '£30', f30, anchor_center=cx)
    d = ImageDraw.Draw(img)
    ctext(d, cx, 596, 'TO SPEND ON FOOD & DRINKS', F(BARLOW, 54), CREAM, track=8)
    d.line([(cx - 300, 676), (cx - 26, 676)], fill=GOLD, width=2); d.line([(cx + 26, 676), (cx + 300, 676)], fill=GOLD, width=2)
    d.polygon([(cx, 666), (cx + 10, 676), (cx, 686), (cx - 10, 676)], fill=GOLD)
    ctext(d, cx, 700, '36 DERRY ST  ·  WOLVERHAMPTON  ·  01902 352027', F(BARLOW, 34), SOFT, track=3)
    # gold authenticity seal with serial, straddling the photo edge
    R_ = 118; sx, sy = W - pw + 70, H - 165
    sl = Image.new('RGBA', (2 * R_ + 40, 2 * R_ + 40), (0, 0, 0, 0)); sdd = ImageDraw.Draw(sl); c = R_ + 20
    pts = []
    for k in range(64):
        ang = k * math.pi / 32; rr = R_ if k % 2 == 0 else R_ - 12
        pts.append((c + rr * math.cos(ang), c + rr * math.sin(ang)))
    sdd.polygon(pts, fill=255)
    sealf = foil(sl.size, lambda dd: dd.polygon(pts, fill=255))
    shd = Image.new('RGBA', sl.size, (0, 0, 0, 0)); shd.putalpha(sealf.split()[3].filter(ImageFilter.GaussianBlur(12)).point(lambda v: v * .7))
    img.alpha_composite(shd, (sx - c, sy - c + 8)); img.alpha_composite(sealf, (sx - c, sy - c))
    d = ImageDraw.Draw(img)
    d.ellipse([sx - R_ + 22, sy - R_ + 22, sx + R_ - 22, sy + R_ - 22], fill=(8, 20, 62), outline=(120, 84, 20), width=3)
    d.ellipse([sx - R_ + 32, sy - R_ + 32, sx + R_ - 32, sy + R_ - 32], outline=(*GOLD, 200), width=2)
    sm = mono.resize((92, int(92 * mono.height / mono.width)), Image.LANCZOS)
    img.alpha_composite(sm, (sx - 46, sy - sm.height // 2 - 16)); d = ImageDraw.Draw(img)
    ctext(d, sx, sy + 40, 'GENUINE', F(BARLOW, 22), GOLD, track=4)
    ctext(d, sx, sy + 64, serial, F(BARLOW, 20), CREAM, track=2)
    return img

total = 4 * VH + 3 * GAP; top = (PH - total) // 2
CUT = (150, 150, 150)
def dashed(p0, p1, dash=26, gap=16, w=3):
    (x0, y0), (x1, y1) = p0, p1; L = math.hypot(x1 - x0, y1 - y0); n = int(L // (dash + gap)) + 1
    for i in range(n):
        s = i * (dash + gap) / L; e = min(1, (i * (dash + gap) + dash) / L)
        pd.line([(x0 + (x1 - x0) * s, y0 + (y1 - y0) * s), (x0 + (x1 - x0) * e, y0 + (y1 - y0) * e)], fill=CUT, width=w)
small = F(JOST, 30)
def make_page(start):
  global pd
  page = Image.new('RGB', (PW, PH), 'white'); pd = ImageDraw.Draw(page)
  for i, (ph, c) in enumerate(PHOTOS):
      y = top + i * (VH + GAP)
      page.paste(voucher(ph, c, f'BA-{start + i:04d}').convert('RGB'), (M, y))
      # dashed cut box right on the voucher edge + full-width guides
      for yy_ in (y - 2, y + VH + 1):
          dashed((20, yy_), (PW - 20, yy_))
      dashed((M - 2, y - 40), (M - 2, y + VH + 40)); dashed((M + VW + 1, y - 40), (M + VW + 1, y + VH + 40))
  pd.text((M, top - 70), '- - - cut along the dotted lines - - -', font=small, fill=CUT)
  return page

os.makedirs(os.path.join(ROOT, 'output'), exist_ok=True)
png = os.path.join(ROOT, 'output', 'builders_arms_30_vouchers_A4.png')
pdf = os.path.join(ROOT, 'output', 'builders_arms_30_vouchers_A4.pdf')
import sys
NP = int(sys.argv[1]) if len(sys.argv) > 1 else 3
pages = [make_page(1 + 4 * k) for k in range(NP)]
pages[0].save(png, optimize=True)
pages[0].save(pdf, resolution=300, save_all=True, append_images=pages[1:])
print('->', pdf)
