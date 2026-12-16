"""Christmas 'gastro pub' reel: clean, elegant, smooth crossfades, gentle snow, thin gold frame.
1080x1920, 30fps, SILENT (silent AAC track). Run from repo root: python scripts/christmas_gastro_reel.py
"""
import subprocess, os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, 'assets'); FD = os.path.join(ROOT, 'brand', 'fonts')
OUT = os.path.join(ROOT, 'output', 'builders_arms_all_i_want_for_christmas.mp4')
def src(n): return os.path.join(A, n)
def font(f, s): return ImageFont.truetype(os.path.join(FD, f), s)
BEBAS = 'bebas-neue-latin-400-normal.woff2'; BARLOW = 'barlow-condensed-latin-600-normal.woff2'
PLAYF = 'playfair-display-latin-600-italic.woff2'; RAJ = 'rajdhani-latin-700-normal.woff2'
GOLD = (235, 194, 95); GOLDD = (217, 162, 39); CREAM = (251, 246, 234); WHITE = (255, 255, 255)
NAVY = np.float32([4, 19, 63])

# ---------- text layers ----------
def layer(fns, top, shadow=True):
    im = Image.new('RGBA', (W, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for f in fns: f(d, im)
    if shadow:
        a = im.split()[3]; blk = Image.new('RGBA', im.size, (0, 0, 0, 255))
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        sh.paste(blk, (0, 3), a.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .75)))
        im = Image.alpha_composite(sh, im)
    arr = np.asarray(im).astype(np.float32) / 255
    ys, _ = np.where(arr[..., 3] > 0.003)
    return arr[ys.min():ys.max() + 1], ys.min() + top

def txt(text, f, y, fill, track=0):
    def fn(d, im):
        ws = [d.textlength(c, font=f) for c in text]; tw = sum(ws) + track * (len(text) - 1); x = (W - tw) / 2
        for c, w_ in zip(text, ws): d.text((x, y), c, font=f, fill=fill); x += w_ + track
    return fn

def rule(y, w=120):
    def fn(d, im): d.line([((W - w) / 2, y), ((W + w) / 2, y)], fill=GOLD, width=3)
    return fn

L = {}
def card(name, kicker, lines, top=200, big=BEBAS, size=150, color=WHITE):
    fns = []; y = 10
    if kicker:
        fns.append(txt(kicker, font(BARLOW, 44), y, GOLD, track=8)); y += 62
        fns.append(rule(y + 6)); y += 34
    for ln in lines:
        fns.append(txt(ln, font(big, size), y, color)); y += int(size * (1.05 if big == BEBAS else 1.25))
    L[name] = layer(fns, top)

L['hk1'] = layer([txt('Christmas,', font(PLAYF, 160), 0, GOLD)], 250)
L['hk2'] = layer([txt('BUT MAKE IT DESI.', font(BEBAS, 150), 0, WHITE)], 470)
card('bar', "THE BUILDER'S ARMS", ['The festive season', 'is here'], top=1180, big=PLAYF, size=100)
card('spread', 'GRAB THE WHOLE GANG', ['FEASTS FOR THE TABLE'], top=210, size=140)
card('sizz', 'STRAIGHT TO YOUR TABLE', ['SIZZLING HOT'], top=210, size=160)
card('wings', 'FROM THE WOK', ['CRISPY CHILLI WINGS'], size=140)
card('hall', 'BRING EVERYONE', ['Good food,', 'great company'], big=PLAYF, size=100)
# end card
mono = Image.open(os.path.join(ROOT, 'brand', 'B_monogram.png')).convert('RGBA'); mono = mono.resize((260, int(260 * mono.height / mono.width)), Image.LANCZOS)
plaque = Image.open(os.path.join(ROOT, 'brand', 'logo_plaque.png')).convert('RGBA'); plaque = plaque.resize((820, int(820 * plaque.height / plaque.width)), Image.LANCZOS)
L['e_mono'] = layer([lambda d, im: im.alpha_composite(mono, ((W - mono.width) // 2, 10))], 300, shadow=False)
L['e1'] = layer([txt('Come enjoy the', font(PLAYF, 96), 0, GOLD)], 640)
L['e2'] = layer([txt('FESTIVE SEASON', font(BEBAS, 160), 0, WHITE)], 760)
L['e3'] = layer([txt('with us', font(PLAYF, 96), 0, GOLD)], 930)
L['e4'] = layer([rule(10, 160)], 1080, shadow=False)
L['e5'] = layer([txt('36 DERRY ST  ·  WOLVERHAMPTON', font(RAJ, 46), 0, CREAM, track=5)], 1120)
L['e5b'] = layer([txt('01902 352027', font(BEBAS, 92), 0, WHITE, track=2)], 1185)
L['e6'] = layer([lambda d, im: im.alpha_composite(plaque, ((W - plaque.width) // 2, 10))], 1330, shadow=False)

def ease(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 3
def put(f, name, alpha, dy=0):
    if alpha <= 0: return
    a, y0 = L[name]; y0 += dy; hh = a.shape[0]; ya, yb = max(0, y0), min(H, y0 + hh)
    s = a[ya - y0:yb - y0]; m = s[..., 3:4] * min(1, alpha)
    f[ya:yb] = f[ya:yb] * (1 - m) + s[..., :3] * 255 * m
def fade_in(f, name, i, start, dur=14, mult=1.0):
    t = (i - start) / dur
    if t >= 0: put(f, name, ease(t) * mult, int(36 * (1 - ease(t))))

# ---------- footage ----------
def frames(path, ss, n, cx=0.5, speed=1.0, interp=False):
    w, h = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                             '-of', 'csv=p=0', path]).decode().strip().split(','))
    if w > h:
        cw = int(h * 9 / 16) // 2 * 2; x = int(min(max(0, cx * w - cw / 2), w - cw)); pre = f'crop={cw}:{h}:{x}:0,'
    else: pre = ''
    sp = f',setpts=PTS/{speed},fps={FPS}' if speed != 1 else ''
    if interp: sp = f',setpts=PTS/{speed},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1'
    vf = f'{pre}hqdn3d=3:2:4:4{sp},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5:5:5:0'
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', str(ss), '-i', path, '-vf', vf, '-frames:v', str(n),
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    last = None
    for i in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: last = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        yield last
    p.stdout.close(); p.wait()

def zoom(fr, z, fx=0.5, fy=0.5):
    if abs(z - 1) < 1e-4: return fr
    M = np.float32([[z, 0, (1 - z) * W * fx], [0, z, (1 - z) * H * fy]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

lut = np.arange(256, dtype=np.float32) / 255
sc = lut + 0.12 * (lut - 0.5) * (1 - np.abs(2 * lut - 1)) * 2
LUT = np.stack([np.clip(sc * 1.03 + .005, 0, 1), sc, np.clip(sc * 0.97 + .01, 0, 1)], 1) * 255
def grade(fr, sat=1.12, exp=1.04):
    f = np.empty(fr.shape, np.float32)
    for c in range(3): f[..., c] = LUT[:, c][fr[..., c]]
    f *= exp; g = f.mean(2, keepdims=True); return g + (f - g) * sat

yy = np.mgrid[0:H, 0:1][0].astype(np.float32)[..., None]
TOP = np.clip(1 - yy / 760, 0, 1) ** 1.6  # soft navy tint behind titles

def shot(path, ss, n, cx=0.5, speed=1.0, interp=False, z0=1.0, z1=1.06, fx=0.5, fy=0.5, text=(), tint=0.5, sat=1.12, exp=1.04, bottom=False):
    for i, fr in enumerate(frames(path, ss, n, cx, speed, interp)):
        t = i / max(1, n - 1); e = t * t * (3 - 2 * t)
        f = grade(zoom(fr, z0 + (z1 - z0) * e, fx, fy), sat, exp)
        if tint: m = (TOP[::-1] if bottom else TOP) * tint; f = f * (1 - m) + NAVY * m
        out = min(1.0, max(0.0, (n - 1 - i - XF) / 8))  # titles fade before the crossfade
        for nm, st in text: fade_in(f, nm, i, st, mult=out)
        yield f

def end_card(n):
    g = np.clip(1 - np.abs(yy / H - 0.45) * 1.3, 0, 1)
    base = NAVY + (np.float32([11, 26, 74]) - NAVY) * g + np.zeros((H, W, 3), np.float32)
    seq = [('e_mono', 0), ('e1', 8), ('e2', 14), ('e3', 20), ('e4', 26), ('e5', 30), ('e5b', 34), ('e6', 40)]
    for i in range(n):
        f = base.copy()
        for nm, st in seq: fade_in(f, nm, i, st, 16)
        yield f

# ---------- snow + gold frame ----------
rng = np.random.default_rng(12)
FL = []
for depth, cnt in ((0.45, 70), (0.75, 45), (1.0, 22)):
    for _ in range(cnt):
        FL.append([rng.uniform(0, W), rng.uniform(-H, H), depth, rng.uniform(0, 6.28)])
FL = np.array(FL, np.float32)
def snow(f, i):
    can = np.zeros((H // 2, W // 2), np.float32)
    for x0, y0, d, ph in FL:
        y = (y0 + i * 3.2 * d) % (H + 60) - 30
        x = (x0 + 22 * d * math.sin(i * 0.03 + ph) + i * 0.4 * d) % W
        cv2.circle(can, (int(x / 2), int(y / 2)), max(1, int(2.6 * d + 0.3)), float(0.85 * d + 0.15), -1, cv2.LINE_AA)
    can = cv2.GaussianBlur(can, (0, 0), 1.1)
    m = cv2.resize(can, (W, H))[..., None]
    return f * (1 - m * 0.9) + 255 * m * 0.9

FRAME = np.zeros((H, W, 1), np.float32)
cv2.rectangle(FRAME, (30, 30), (W - 31, H - 31), 1.0, 2, cv2.LINE_AA)
FRAME2 = np.zeros((H, W, 1), np.float32); cv2.rectangle(FRAME2, (40, 40), (W - 41, H - 41), 0.5, 1, cv2.LINE_AA)
FR = np.clip(FRAME + FRAME2, 0, 1) * 0.85
GOLDF = np.float32(GOLD)

os.makedirs(os.path.dirname(OUT), exist_ok=True); TMP = OUT + '.tmp.mp4'
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '14M', '-bufsize', '28M', '-profile:v', 'high',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', TMP], stdin=subprocess.PIPE)
N = [0]
def emit(f):
    f = snow(f, N[0]); f = f * (1 - FR) + GOLDF * FR; N[0] += 1
    enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())

# ======== "All I want for Christmas is..." trend reel ========
XF = 0
ANTON = 'anton-latin-400-normal.woff2'
SOFT = (246, 226, 160)  # soft champagne gold like the trend text

def kin(text, size, top, color=SOFT, maxw=940):
    f = font(ANTON, size); d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    lines, cur = [], ''
    for ch in text:
        if d0.textlength(cur + ch, font=f) > maxw: lines.append(cur); cur = ch
        else: cur += ch
    lines.append(cur)
    fns = [txt(ln, f, 10 + k * int(size * 1.02), color) for k, ln in enumerate(lines)]
    return layer(fns, top)

def putl(f, lay, alpha=1.0):
    L['_k'] = lay; put(f, '_k', alpha)

WORDS = [('all', 0), ('I', 8), ('want', 15), ('for', 24)]
WL = {w: layer([txt(w, font(PLAYF, 190), 0, SOFT)], 280 + k * 235) for k, (w, _) in enumerate(WORDS)}

def intro():
    n = 118
    for i, fr in enumerate(frames(src('IMG_0945.mp4'), 0.3, n, cx=0.3)):
        t = i / (n - 1); f = grade(zoom(fr, 1.0 + 0.08 * t, 0.5, 0.3), 1.12, 1.05)
        m = TOP * 0.45; f = f * (1 - m) + NAVY * m
        if i < 44:
            for w, st in WORDS:
                if i >= st: L['_w'] = WL[w]; fade_in(f, '_w', i, st, dur=5)
        else:
            k = i - 44; na = min(22, 1 + k // 3)
            s = 'CHRISTMA' + 'A' * na + ('S' * min(9, (k - 62) // 2 + 1) if k >= 62 else '')
            putl(f, kin(s, 170, 300))
        yield f

def iss():
    n = 40
    for i, fr in enumerate(frames(src('crispy_chilli_wings_IMG_1298.mp4'), 6.0, n, cx=0.5)):
        f = grade(zoom(fr, 1.04 + 0.05 * i / n, 0.5, 0.45), 1.12, 1.05)
        m = TOP * 0.45; f = f * (1 - m) + NAVY * m
        putl(f, kin('I' + 'S' * min(10, 1 + i // 3), 190, 520))
        yield f

def clip(path, ss, n, cx=0.5, crop=None, z0=1.04, z1=1.12):
    if crop:  # strip letterbox, keep 9:16
        tmp = os.path.join('/tmp', 'xm_' + os.path.basename(path))
        if not os.path.exists(tmp):
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-vf', crop, '-c:v', 'libx264', '-crf', '14', '-an', tmp], check=True)
        path = tmp
    for i, fr in enumerate(frames(path, ss, n, cx)):
        t = i / max(1, n - 1); yield grade(zoom(fr, z0 + (z1 - z0) * t), 1.14, 1.05)

def pic(name, n, panel_h=None, cx=0.5, cy=0.5, z0=1.02, z1=1.10):
    im = ImageOps.exif_transpose(Image.open(src(name))).convert('RGB'); iw, ih = im.size
    sc = max(W / iw, H / ih); bg = im.resize((int(iw * sc) + 1, int(ih * sc) + 1), Image.BICUBIC)
    bx, by = (bg.width - W) // 2, (bg.height - H) // 2
    if panel_h is None:  # full bleed
        x = int(min(max(0, cx * bg.width - W / 2), bg.width - W))
        base = np.asarray(im.resize(bg.size, Image.LANCZOS).crop((x, by, x + W, by + H))).astype(np.float32)
    else:
        bgb = np.asarray(bg.crop((bx, by, bx + W, by + H)).filter(ImageFilter.GaussianBlur(45))).astype(np.float32) * 0.9
        ar = W / panel_h; cw, ch = (iw, iw / ar) if iw / ih < ar else (ih * ar, ih)
        x = min(max(0, cx * iw - cw / 2), iw - cw); y = min(max(0, cy * ih - ch / 2), ih - ch)
        pnl = np.asarray(im.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((W, panel_h), Image.LANCZOS)).astype(np.float32)
        m = np.ones((panel_h, 1, 1), np.float32); fe = 140
        m[:fe, 0, 0] = np.linspace(0, 1, fe) ** 1.5; m[-fe:, 0, 0] = np.linspace(1, 0, fe) ** 1.5
        top = (H - panel_h) // 2; base = bgb.copy()
        base[top:top + panel_h] = bgb[top:top + panel_h] * (1 - m) + pnl * m
    base = np.clip(base, 0, 255).astype(np.uint8)
    for i in range(n):
        t = i / max(1, n - 1); yield grade(zoom(base, z0 + (z1 - z0) * t), 1.12, 1.04)

D = 22  # food flash length (frames)
VEG = 'crop=634:1128:43:76'
SHOTS = [  # (maker, crossfade_in, snow)
    (intro, 0, True),
    (iss, 0, True),
    (lambda: clip(src('IMG_0986.mp4'), 0.3, D, cx=0.45), 0, False),          # mixed grill on the flame
    (lambda: clip(src('IMG_0674.mp4'), 3.0, D), 0, False),                   # lamb chops in the tandoor
    (lambda: pic('IMG_0555.jpeg', D, panel_h=1500, cy=0.55), 0, False),      # salt & pepper chicken
    (lambda: clip(src('veg_mixed_grill_sizzler.mp4'), 2.0, D, crop=VEG), 0, False),  # veg grill
    (lambda: pic('image_4.jpg', D), 0, False),                               # shahi bhuna
    (lambda: pic('IMG_0979.jpeg', D, panel_h=1350, cx=0.52, cy=0.6), 0, False),      # cheesy chilli chips
    (lambda: clip(src('IMG_0983.mp4'), 2.0, D), 0, False),                   # chicken tikka tandoor
    (lambda: pic('image_5.jpg', D, panel_h=1400, cx=0.45), 0, False),        # maharaja mushrooms
    (lambda: clip(src('crispy_chilli_wings_IMG_1305.mp4'), 0.5, D), 0, False),       # crispy chilli wings
    (lambda: pic('IMG_0970.jpeg', D, panel_h=1350), 0, False),               # bhuna, mushrooms, s&p
    (lambda: pic('mixy.jpg', 48, panel_h=1500, z0=1.0, z1=1.08), 0, False),  # mixed grill hero
    (lambda: end_card(120), 12, True),
]

def emit2(f, sn):
    if sn: f = snow(f, N[0])
    f = f * (1 - FR) + GOLDF * FR; N[0] += 1
    enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())

prev = None
for mk, xf, sn in SHOTS:
    for i, f in enumerate(mk()):
        if xf and i < xf and prev is not None:
            a = (i + 1) / (xf + 1); f = prev * (1 - a) + f * a
        else:
            prev_cand = f
        emit2(f, sn)
        prev = f if not xf or i >= xf else prev
enc.stdin.close(); enc.wait(); os.replace(TMP, OUT)
print('frames', N[0], 'secs', round(N[0] / FPS, 1), '->', OUT)
