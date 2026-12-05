"""Crispy Chilli Wings: cinematic 'chapter' reel. 1080x1920, 30fps, SILENT.
Run from repo root: python scripts/wings_cinematic_reel.py
"""
import subprocess, os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, 'assets')
FD = os.path.join(ROOT, 'brand', 'fonts')
OUT = os.path.join(ROOT, 'output', 'builders_arms_crispy_chilli_wings_cinematic.mp4')
def clip(n): return os.path.join(A, f'crispy_chilli_wings_IMG_{n}.mp4')
def font(f, s): return ImageFont.truetype(os.path.join(FD, f), s)
ANTON = 'anton-latin-400-normal.woff2'; BEBAS = 'bebas-neue-latin-400-normal.woff2'
BARLOW = 'barlow-condensed-latin-600-normal.woff2'; RAJ = 'rajdhani-latin-700-normal.woff2'
PLAYF = 'playfair-display-latin-600-italic.woff2'
GOLD = (240, 180, 41); GOLD2 = (235, 194, 95); NAVY = (11, 26, 74); WHITE = (255, 255, 255)

# ---------------- text layers (RGBA float arrays, cropped to bbox) ----------------
def layer(draw_fn, shadow=True, glow=0):
    im = Image.new('RGBA', (W, 900), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(im), im)
    if shadow:
        a = im.split()[3]
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        blk = Image.new('RGBA', im.size, (0, 0, 0, 255))
        sh.paste(blk, (0, 0), a.filter(ImageFilter.GaussianBlur(14)).point(lambda v: min(255, int(v * 1.6))))
        hard = Image.new('RGBA', im.size, (0, 0, 0, 0)); hard.paste(blk, (0, 7), a.point(lambda v: int(v * .6)))
        base = Image.alpha_composite(sh, hard); im = Image.alpha_composite(base, im)
    arr = np.asarray(im).astype(np.float32) / 255
    ys, xs = np.where(arr[..., 3] > 0.003)
    return arr[ys.min():ys.max() + 1], ys.min()

def centered(text, f, y, fill, track=0):
    def fn(d, im):
        if track:
            ws = [d.textlength(c, font=f) for c in text]; tw = sum(ws) + track * (len(text) - 1)
            x = (W - tw) / 2
            for c, w_ in zip(text, ws): d.text((x, y), c, font=f, fill=fill); x += w_ + track
        else:
            tw = d.textlength(text, font=f); d.text(((W - tw) / 2, y), text, font=f, fill=fill)
    return fn

def hl_box(text, f, y, pad=30, rot=-2):
    def fn(d, im):
        tw = d.textlength(text, font=f); asc, desc = f.getmetrics()
        box = Image.new('RGBA', (int(tw + pad * 2), asc + 16), GOLD + (255,))
        bd = ImageDraw.Draw(box); bd.text((pad, 4), text, font=f, fill=NAVY)
        box = box.rotate(rot, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(box, (int((W - box.width) / 2), y))
    return fn

def T(draw_fns, top, **kw):
    def fn(d, im):
        for g in draw_fns: g(d, im)
    arr, y0 = layer(fn, **kw); return (arr, y0 + top)

L = {}
L['hook1'] = T([centered('THIS IS HOW', font(ANTON, 150), 20, WHITE)], 300)
L['hook2'] = T([centered('WE DO', font(ANTON, 150), 20, WHITE)], 470)
L['hook3'] = T([hl_box('WINGS.', font(ANTON, 170), 20)], 640)
L['pres'] = T([centered("THE BUILDER'S ARMS PRESENTS", font(BARLOW, 46), 10, GOLD, track=9)], 560)
L['t1'] = T([centered('CRISPY CHILLI', font(BEBAS, 190), 10, WHITE)], 640)
L['t2'] = T([centered('WINGS', font(BEBAS, 300), 10, GOLD2)], 810)
L['t3'] = T([centered('made from scratch, to order', font(PLAYF, 58), 10, WHITE)], 1150)
CH = [('01', 'THE GARLIC', 'Straight into a smoking hot wok'),
      ('02', 'THE FIRE', 'Proper wok flame. No shortcuts.'),
      ('03', 'THE SAUCE', 'Our chilli sauce, cooked down'),
      ('04', 'THE TOSS', 'Wings coated in every drop'),
      ('05', 'THE PLATE', 'Spring onion on top. Done.')]
for num, title, sub in CH:
    L['n' + num] = T([centered(f'{num} / 05', font(BARLOW, 50), 10, GOLD, track=10)], 190)
    L['c' + num] = T([centered(title, font(BEBAS, 170), 10, WHITE)], 250)
    L['s' + num] = T([centered(sub, font(PLAYF, 52), 10, WHITE)], 440)
L['h0'] = T([centered("THE BUILDER'S ARMS", font(BARLOW, 46), 10, GOLD, track=12)], 135)
L['h1'] = T([centered('CRISPY CHILLI', font(ANTON, 140), 10, WHITE)], 190)
L['h2'] = T([hl_box('WINGS', font(ANTON, 160), 10)], 345)
L['h3'] = T([centered('Garlic  ·  Fire  ·  Chilli sauce  ·  Spring onion', font(RAJ, 44), 10, WHITE, track=1)], 1440)
# end card
plaque = Image.open(os.path.join(ROOT, 'brand', 'logo_plaque.png')).convert('RGBA')
plaque = plaque.resize((860, int(860 * plaque.height / plaque.width)), Image.LANCZOS)
def put_plaque(d, im): im.alpha_composite(plaque, ((W - plaque.width) // 2, 20))
L['e0'] = T([put_plaque], 330)
L['e1'] = T([centered('TAG WHO', font(ANTON, 150), 10, WHITE)], 620)
L['e2'] = T([hl_box("YOU'RE BRINGING", font(ANTON, 130), 10)], 790)
L['e3'] = T([centered('36 DERRY ST  ·  WOLVERHAMPTON', font(RAJ, 52), 10, WHITE, track=4)], 1080)
L['e4'] = T([centered('01902 352027', font(ANTON, 120), 10, GOLD2)], 1160)

def ease_out(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 3
def back_out(t):
    t = min(1, max(0, t)); c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

def put(f, name, alpha=1.0, dy=0, reveal=1.0):
    """composite layer; reveal<1 masks it (text rises out of a line at its baseline)."""
    if alpha <= 0: return
    a, y0 = L[name]; hh = a.shape[0]
    rv = ease_out(reveal); shift = int((1 - rv) * hh * 0.9)
    src = a[:hh - shift] if shift < hh else None
    if src is None or src.shape[0] == 0: return
    yy = y0 + shift + dy
    ya, yb = max(0, yy), min(H, yy + src.shape[0])
    if ya >= yb: return
    s = src[ya - yy:yb - yy]; m = s[..., 3:4] * min(1, alpha)
    f[ya:yb] = f[ya:yb] * (1 - m) + s[..., :3] * 255 * m

def anim(f, name, i, start, dur=12, style='rise'):
    t = (i - start) / dur
    if t < 0: return
    if style == 'rise': put(f, name, min(1, t * 2), 0, reveal=t)
    elif style == 'pop': put(f, name, min(1, t * 2.5), int(70 * (1 - back_out(t))))
    elif style == 'fade': put(f, name, t, int(20 * (1 - ease_out(t))))

# ---------------- footage ----------------
def frames(src, ss, n, cx=0.5, speed=1.0, interp=False, vertical=False):
    if vertical: vf = f'scale={W}:{H}:flags=lanczos'
    else:
        x = int(min(max(0, cx * 1920 - 304), 1920 - 608))
        vf = f'crop=608:1080:{x}:0'
        if speed < 1 and interp:
            vf += f",setpts=PTS/{speed},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
        elif speed != 1: vf += f',setpts=PTS/{speed},fps={FPS}'
        vf += f',scale={W}:{H}:flags=lanczos,unsharp=5:5:0.9:5:5:0'
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', str(ss), '-i', src, '-vf', vf, '-frames:v', str(n),
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    last = None
    for i in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: last = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        yield last
    p.stdout.close(); p.wait()

def zoom(fr, z, fx=0.5, fy=0.5, dx=0, dy=0):
    if abs(z - 1) < 1e-4 and dx == 0 and dy == 0: return fr
    M = np.float32([[z, 0, (1 - z) * W * fx + dx], [0, z, (1 - z) * H * fy + dy]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

# grade: gentle S-curve, warm highlights, teal-ish deep shadows, controlled saturation
lut = np.arange(256, dtype=np.float32) / 255
s_curve = lut + 0.22 * (lut - 0.5) * (1 - np.abs(2 * lut - 1)) * 2  # contrast
R = np.clip(s_curve * 1.035 + 0.006, 0, 1); G = np.clip(s_curve * 1.0, 0, 1); B = np.clip(s_curve * 0.95 + 0.025 * (1 - lut) ** 3, 0, 1)
LUT = np.stack([R, G, B], 1) * 255
def grade(fr, sat=1.08):
    f = np.empty(fr.shape, np.float32)
    for c in range(3): f[..., c] = LUT[:, c][fr[..., c]]
    g = f.mean(2, keepdims=True); return g + (f - g) * sat

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1 - 0.55 * np.clip(np.sqrt(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2) - 0.45, 0, 1) ** 1.4, 0, 1)[..., None]
TOPGRAD = np.clip(1 - yy[:, :1, None] / 820, 0, 1) ** 1.5  # darken behind top titles
rng = np.random.default_rng(7)
GRAIN = [cv2.resize(rng.normal(0, 4, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None] for _ in range(6)]
LEAK = np.exp(-(((xx - W * 0.9) / (W * 0.55)) ** 2 + ((yy - H * 0.12) / (H * 0.35)) ** 2))[..., None] * np.float32([255, 150, 50])

# embers: rising glowing particles
NE = 70
EM = dict(x=rng.uniform(0, W, NE), y=rng.uniform(0, H, NE), vy=rng.uniform(4, 13, NE), vx=rng.uniform(-1.5, 1.5, NE),
          r=rng.uniform(1.5, 4.5, NE), ph=rng.uniform(0, 6.28, NE))
def embers(f, i, k=1.0):
    can = np.zeros((H // 2, W // 2, 3), np.float32)
    for j in range(NE):
        y = (EM['y'][j] - EM['vy'][j] * i) % (H + 100) - 50
        x = (EM['x'][j] + EM['vx'][j] * i + 18 * math.sin(i * 0.07 + EM['ph'][j])) % W
        fl = 0.6 + 0.4 * math.sin(i * 0.5 + EM['ph'][j] * 3)
        cv2.circle(can, (int(x / 2), int(y / 2)), max(1, int(EM['r'][j] / 2 + .5)), (255 * fl, 150 * fl, 40 * fl), -1, cv2.LINE_AA)
    glow = cv2.GaussianBlur(can, (0, 0), 3) * 2.2 + can
    f += cv2.resize(glow, (W, H)) * k

# ---------------- encoder ----------------
os.makedirs(os.path.dirname(OUT), exist_ok=True)
TMP = OUT + '.tmp.mp4'
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest',
                        '-c:v', 'libx264', '-preset', 'slow', '-maxrate', '14M', '-bufsize', '28M', '-crf', '21', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', TMP], stdin=subprocess.PIPE)
GI = [0]
def emit(f):
    f = f * (0.7 + 0.3 * VIG) + GRAIN[GI[0] % 6]; GI[0] += 1
    enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())

def whip(f, k, direction=1):
    """k 0..1 strength: horizontal motion blur + shove."""
    if k <= 0: return f
    ks = int(4 + 140 * k) | 1
    f = cv2.blur(f, (ks, 1)); return np.roll(f, int(direction * 260 * k), 1)

def shot(src, ss, n, cx=0.5, speed=1.0, interp=False, vertical=False, z0=1.0, z1=1.08, fx=0.5, fy=0.5,
         text=(), topgrad=False, ember=0.0, flash_in=0, whip_in=0, whip_out=0, shake=0, leak=0, sat=1.08, post=None):
    for i, fr in enumerate(frames(src, ss, n, cx, speed, interp, vertical)):
        t = i / max(1, n - 1); e = t * t * (3 - 2 * t)
        z = z0 + (z1 - z0) * e
        dx = dy = 0
        if shake and i < shake:
            a = (shake - i) / shake; dx = 14 * a * (1 if i % 2 else -1); dy = 9 * a * (1 if i % 3 else -1)
        f = grade(zoom(fr, z, fx, fy, dx, dy), sat)
        if post: f = post(f, i)
        if ember: embers(f, GI[0], ember)
        if leak: f += LEAK * leak * max(0, 1 - i / 14) if i < 14 else 0
        if topgrad: f *= 1 - (0.62 if topgrad is True else topgrad) * TOPGRAD
        for nm, st, *rest in text: anim(f, nm, i, st, *rest)
        if whip_in and i < whip_in: f = whip(f, (1 - i / whip_in) ** 2, -1)
        if whip_out and i >= n - whip_out: f = whip(f, ((i - (n - whip_out) + 1) / whip_out) ** 2, -1)
        if flash_in and i < flash_in: f = f + (255 - f) * (1 - i / flash_in) * 0.9
        emit(f)

# ================= TIMELINE =================
# 1. HOOK: wok fireball, punch-in, text slams
shot(clip(1298), 5.6, 48, cx=0.45, z0=1.28, z1=1.08, flash_in=4, shake=8, sat=1.0, topgrad=True,
     text=[('hook1', 2, 8, 'pop'), ('hook2', 12, 8, 'pop'), ('hook3', 22, 9, 'pop')])
# 2. flash montage (white frame between each)
for src, ss, cx, z in [(1302, 7.0, 0.5, 1.15), (1303, 1.0, 0.5, 1.25), (1297, 0.0, 0.62, 1.1), (1299, 3.0, 0.45, 1.15)]:
    shot(clip(src), ss, 9, cx=cx, z0=z, z1=z + 0.08, flash_in=2, post=lambda f, i: f * 0.92)
# 3. title over the empty smoking wok + embers
shot(clip(1296), 0.5, 66, cx=0.4, z0=1.12, z1=1.0, ember=1.0, whip_out=5, sat=0.95,
     post=lambda f, i: f * 0.45,
     text=[('pres', 4, 14, 'fade'), ('t1', 12, 12), ('t2', 20, 14, 'pop'), ('t3', 34, 16, 'fade')])
# 4. 01 GARLIC
chap = lambda nm: [('n' + nm, 2, 10, 'fade'), ('c' + nm, 6, 12), ('s' + nm, 16, 14, 'fade')]
shot(clip(1296), 9.0, 55, cx=0.42, z0=1.0, z1=1.12, fx=0.42, fy=0.55, topgrad=True, ember=0.5, whip_in=5, text=chap('01'))
shot(clip(1297), 0.0, 33, cx=0.55, z0=1.05, z1=1.15, topgrad=0.85, post=lambda f, i: f * 0.85, ember=0.7, whip_out=5, leak=0.0,
     text=[('n01', -99), ('c01', -99), ('s01', -99)])
# 5. 02 FIRE: slow-mo fireball
shot(clip(1298), 5.4, 96, cx=0.45, speed=0.5, interp=True, z0=1.0, z1=1.14, topgrad=0.85, ember=1.2, whip_in=5, whip_out=5,
     leak=0.6, sat=1.0, text=chap('02'))
# 6. 03 SAUCE
shot(clip(1299), 0.6, 36, cx=0.55, z0=1.05, z1=1.12, fy=0.6, topgrad=0.85, whip_in=5, post=lambda f, i: f * 0.85, text=chap('03'))
shot(clip(1299), 2.4, 36, cx=0.45, z0=1.0, z1=1.1, fy=0.6, topgrad=True, flash_in=2,
     text=[('n03', -99), ('c03', -99), ('s03', -99)])
shot(clip(1300), 0.4, 32, cx=0.55, z0=1.08, z1=1.0, fy=0.6, topgrad=True, whip_out=5, text=[('n03', -99), ('c03', -99), ('s03', -99)])
# 7. 04 TOSS
keep4 = [('n04', -99), ('c04', -99), ('s04', -99)]
shot(clip(1302), 5.0, 40, cx=0.5, speed=1.15, z0=1.05, z1=1.15, fy=0.62, topgrad=True, whip_in=5, text=chap('04'))
shot(clip(1302), 11.0, 34, cx=0.55, z0=1.12, z1=1.02, fy=0.62, topgrad=True, flash_in=2, text=keep4)
shot(clip(1302), 17.4, 38, cx=0.55, speed=1.2, z0=1.0, z1=1.1, fy=0.62, topgrad=True, whip_out=5, text=keep4)
# 8. 05 PLATE
shot(clip(1304), 0.8, 48, cx=0.48, z0=1.0, z1=1.1, fy=0.72, topgrad=True, whip_in=5, leak=0.5, text=chap('05'))
shot(clip(1303), 1.0, 42, cx=0.5, z0=1.15, z1=1.28, fy=0.55, flash_in=2)
# 9. HERO: native vertical overhead spin, whole plate, text above and below the food
shot(clip(1305), 0.0, 150, vertical=True, z0=1.0, z1=1.07, fx=0.43, fy=0.56, flash_in=5, leak=0.7, sat=1.1,
     text=[('h0', 8, 14, 'fade'), ('h1', 14, 12, 'pop'), ('h2', 24, 12, 'pop'), ('h3', 40, 16, 'fade')])
# 10. END CARD over blurred, darkened hero
def endpost(f, i):
    s = cv2.resize(cv2.resize(f, (W // 8, H // 8)), (W, H), interpolation=cv2.INTER_CUBIC)
    return s * 0.38 + np.float32([4, 19, 63]) * 0.25
shot(clip(1305), 4.0, 33, vertical=True, z0=1.12, z1=1.14, fx=0.43, fy=0.51, ember=0.6, post=endpost,
     text=[('e0', 2, 14, 'pop'), ('e1', 8, 12, 'pop'), ('e2', 14, 12, 'pop'), ('e3', 22, 14, 'fade'), ('e4', 26, 14, 'pop')])
shot(clip(1305), 4.0, 75, vertical=True, z0=1.14, z1=1.14, fx=0.43, fy=0.51, ember=0.6, post=lambda f, i: endpost(f, 0),
     text=[('e0', -99), ('e1', -99), ('e2', -99), ('e3', -99), ('e4', -99)])

enc.stdin.close(); enc.wait(); os.replace(TMP, OUT)
print('frames', GI[0], 'secs', GI[0] / FPS, '->', OUT)
