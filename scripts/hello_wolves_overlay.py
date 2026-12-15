"""Curved 'Hello Wolverhampton' text over a portrait photo -> 1080x1350 post.
Usage: python scripts/hello_wolves_overlay.py in.png out.jpg ["Hello Wolverhampton"] [arc_y]
"""
import sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, dst = sys.argv[1], sys.argv[2]
text = sys.argv[3] if len(sys.argv) > 3 else 'Hello Wolverhampton'
arc_y = int(sys.argv[4]) if len(sys.argv) > 4 else 230
W, H = 1080, 1350
im = ImageOps.fit(ImageOps.exif_transpose(Image.open(src)).convert('RGB'), (W, H), Image.LANCZOS, centering=(0.5, 0.4))
font = ImageFont.truetype(os.path.join(ROOT, 'brand/fonts/playfair-display-latin-600-italic.woff2'), 92)
GOLD = (240, 196, 90)
# lay glyphs on a gentle upward arc (rising left to right, like the reference)
layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
widths = [font.getlength(c) for c in text]; total = sum(widths)
R = 1500.0; cx = W / 2; cy = arc_y + R
start = -total / 2 / R
a = start
for c, w in zip(text, widths):
    mid = a + (w / 2) / R
    x = cx + R * math.sin(mid); y = cy - R * math.cos(mid) - 90 * (mid / abs(start) if start else 0)  # slight tilt up to the right
    g = Image.new('RGBA', (int(w) + 60, 160), (0, 0, 0, 0))
    ImageDraw.Draw(g).text((30, 10), c, font=font, fill=GOLD + (255,))
    g = g.rotate(-math.degrees(mid) + 4.5, resample=Image.BICUBIC, expand=True)
    layer.alpha_composite(g, (int(x - g.width / 2), int(y - g.height / 2)))
    a += w / R
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
sh.paste((0, 0, 0, 255), (0, 4), layer.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.7)))
out = Image.alpha_composite(Image.alpha_composite(im.convert('RGBA'), sh), layer)
out.convert('RGB').save(dst, quality=95)
print('->', dst)
