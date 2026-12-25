"""Christmas Day greeting post -> output/builders_arms_christmas_day_{feed,story}.jpg"""
import cv2
from festive_hours_poster import *
src = np.asarray(Image.open(os.path.join(ROOT, 'assets', 'ai', 'christmas_wreath_bg.png')).convert('RGB')).astype(np.float32)
k = src.shape[1] / 1080; CX, CY = 543, 668  # wreath centre in 1080-wide units
def wreath(H, cy, s):
    """Draw scene with wreath centre at (540, cy), scaled by s, with the ring's hole opened up a little."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); dx, dy = (xx - 540) / s, (yy - cy) / s; r = np.hypot(dx, dy) + 1e-3
    rs = np.interp(r, [0, 243, 640, 3000], [0, 212, 640, 3000]).astype(np.float32); q = rs / r
    sx, sy = CX + dx * q, CY + dy * q
    im = cv2.remap(src, sx * k, sy * k, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT_101)
    h = src.shape[0] / k; a = np.clip(np.minimum(sy, h - sy) / 90, 0, 1); a = (a * a * (3 - 2 * a))[..., None]  # melt picture edges into navy
    if H < 1500: a[:] = 1
    out = im * a + np.float32([13, 27, 52]) * (1 - a)
    if H > 1500:  # carry the snow and bokeh on past the picture
        g = np.random.default_rng(8); b = np.zeros((H, W, 3), np.float32); sn = np.zeros((H, W), np.float32)
        for _ in range(26):
            y = g.uniform(0, 190) if g.random() < .5 else g.uniform(H - 330, H)
            x = g.uniform(0, W)
            if y < 1720 and y > 300 and 250 < x < 830: continue  # keep clear of the opening time
            l = np.zeros((H, W), np.float32); cv2.circle(l, (int(x), int(y)), int(g.uniform(22, 38)), 1, -1, cv2.LINE_AA)
            b += cv2.GaussianBlur(l, (0, 0), 2.5)[..., None] * np.float32([225, 165, 92]) * g.uniform(.12, .55)
        for _ in range(420): cv2.circle(sn, (int(g.uniform(0, W) * 8), int(g.uniform(0, H) * 8)), int(g.uniform(1, 4) * 8), float(g.uniform(.3, .9)), -1, cv2.LINE_AA, 3)
        out += (b + cv2.GaussianBlur(sn, (0, 0), 1.1)[..., None] * 225) * (1 - a)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
def make_day(name, H, cy, s, py, pw, oy):
    im = wreath(H, cy, s); z = lambda v: round(v * s)
    p = Image.open(os.path.join(ROOT, 'brand', 'logo_plaque.png')).convert('RGBA'); p = p.resize((pw, round(pw * p.height / p.width)), Image.LANCZOS)
    im.paste(p, ((W - pw) // 2, py), p)
    put(im, 'We wish you a very', F(PLAYF, z(38)), cy - z(158))
    put(im, 'Merry', F(PLAYF, z(114)), cy - z(104), foil=True)
    put(im, 'Christmas', F(PLAYF, z(93)), cy + z(14), foil=True)
    put(im, "FROM THE BUILDER'S ARMS FAMILY", F(BARLOW, z(25)), cy + z(116), CREAM, tr=1)
    put(im, 'OPEN CHRISTMAS DAY', F(BARLOW, 34), oy, CREAM, tr=6)
    put(im, '11:30AM TO 4PM', F(BEBAS, 76), oy + 42, foil=True)
    im.save(os.path.join(ROOT, 'output', f'builders_arms_christmas_day_{name}.jpg'), quality=96, subsampling=0)
make_day('feed', 1350, 625, .96, 38, 440, 1222)
make_day('story', 1920, 900, 1.06, 225, 560, 1540)
