"""'Fire to table' brand film. 1080x1920, 30fps, cut to a 100 BPM grid (18 frames a beat).
python fire_to_table_film.py -> output/_fire_to_table_picture.mp4 (silent picture; sound added by fire_to_table_sound.py)"""
import os, sys, math, subprocess, tempfile
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1)
W, H, FPS, B = 1080, 1920, 30, 18
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, 'assets'); FD = os.path.join(ROOT, 'brand', 'fonts')
WORK = os.environ.get('WORK', os.path.join(tempfile.gettempdir(), 'ftt')); os.makedirs(WORK, exist_ok=True)
OUT = os.path.join(ROOT, 'output', '_fire_to_table_picture.mp4')
PLAY = os.path.join(FD, 'playfair-display-latin-600-italic.woff2'); BARL = os.path.join(FD, 'barlow-condensed-latin-600-normal.woff2')
CREAM = (255, 246, 226); GOLD = (235, 194, 95)

# ---------- footage ----------
def probe(p):
    return tuple(map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p]).decode().strip().strip(',').split(',')[:2]))

def read(name, ss, n, w=W, h=H, cx=.5, cy=.5, speed=1.0, stab=True, k=''):
    """Stabilise, denoise, crop to the target shape, scale. Returns n frames."""
    p = os.path.join(A, name + '.mp4'); iw, ih = probe(p); dur = n / FPS * speed + .15
    pre = ''
    if stab:
        trf = os.path.join(WORK, f'{name}_{k}.trf')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-t', str(dur), '-i', p, '-vf', f'vidstabdetect=shakiness=6:accuracy=12:result={trf}', '-f', 'null', '-'], check=True)
        pre = f'vidstabtransform=input={trf}:smoothing=20:maxshift=60:optzoom=1:zoomspeed=0.1:interpol=bicubic,'
    ar = w / h
    cw, ch = (ih * ar, ih) if iw / ih > ar else (iw, iw / ar)
    cw, ch = int(cw) // 2 * 2, int(ch) // 2 * 2
    vf = f'{pre}hqdn3d=2.5:2:5:5,crop={cw}:{ch}:{int((iw-cw)*cx)}:{int((ih-ch)*cy)},setpts=(PTS-STARTPTS)/{speed},fps={FPS},scale={w}:{h}:flags=lanczos,unsharp=7:7:0.55:3:3:0'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-t', str(dur), '-i', p, '-vf', vf, '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    assert len(fr) >= n - 2, (name, len(fr), n)
    return [fr[min(i, len(fr) - 1)] for i in range(n)]

# ---------- one look for every clip ----------
X = np.linspace(0, 1, 256, dtype=np.float32)
S = X * X * (3 - 2 * X); CURVE = X * .72 + S * .28
def grade(fr, exp=1.0, wb=(1, 1, 1), sat=1.08, deyel=0.0, bloom=.16):
    f = cv2.LUT(fr, np.clip(X * exp * 255, 0, 255).astype(np.uint8))
    if deyel:  # table lights go green-yellow on the phone: bring them back to warm oak
        hsv = cv2.cvtColor(f, cv2.COLOR_RGB2HSV).astype(np.float32); h = hsv[..., 0]
        m = np.clip(1 - np.abs(h - 28) / 9, 0, 1) * deyel
        hsv[..., 0] = h - 10 * m; hsv[..., 1] *= 1 - .38 * m; hsv[..., 2] *= 1 - .10 * m
        f = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2RGB)
    f = f.astype(np.float32) / 255 * np.float32(wb)
    f = np.interp(np.clip(f, 0, 1), X, CURVE).astype(np.float32)
    l = f @ np.float32([.3, .59, .11]); l = l[..., None]
    f = l + (f - l) * sat
    f += (1 - l) ** 3 * np.float32([-.004, .002, .016]) + l ** 2 * np.float32([.018, .006, -.016])  # navy shadows, gold highlights
    if bloom:  # soft halation on flames and shine
        s = cv2.resize(f, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA)
        s = cv2.GaussianBlur(np.clip(s - .62, 0, 1), (0, 0), 9)
        f += cv2.resize(s, (f.shape[1], f.shape[0])) * np.float32([1, .72, .42]) * bloom * 2.2
    return np.clip(f, 0, 1) * 255

def zoom(fr, z, fx=.5, fy=.5, rot=0):
    h, w = fr.shape[:2]; M = cv2.getRotationMatrix2D((w * fx, h * fy), rot, z)
    return cv2.warpAffine(fr, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def ease(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 3
def smooth(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)

# ---------- type ----------
def text_layer(rows, y):
    """rows: (text, font, size, colour, tracking, gap_after)"""
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    for t, fnt, sz, col, tr, gap in rows:
        f = ImageFont.truetype(fnt, sz)
        if tr:
            ws = [d.textlength(c, font=f) for c in t]; x = (W - sum(ws) - tr * (len(t) - 1)) / 2
            for c, w in zip(t, ws): d.text((x, y), c, font=f, fill=col); x += w + tr
        else: d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=col)
        y += gap
    return im
def shadowed(im, k=.62, r=26):
    sh = Image.new('RGBA', im.size); sh.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * k * 2))))
    return Image.alpha_composite(sh, im)
def comp(f, im_arr, a, dy=0):
    if a <= 0: return f
    if dy: im_arr = np.roll(im_arr, int(dy), 0)
    m = im_arr[..., 3:] * a; return f * (1 - m) + im_arr[..., :3] * 255 * m
def arr(im): return np.asarray(im).astype(np.float32) / 255
def words(i, n, start=8, inn=12, out=10):
    return ease((i - start) / inn) * min(1, max(0, (n - 1 - i) / out)), 22 * (1 - ease((i - start) / inn))

# ---------- shots ----------
def simple(name, ss, beats, z=(1.0, 1.07), f=(.5, .5), g={}, r={}, text=None, inn=0, k='a'):
    n = beats * B; fr = read(name, ss, n, k=k, **r); T = arr(shadowed(text)) if text else None
    for i in range(n):
        im = grade(zoom(fr[i], z[0] + (z[1] - z[0]) * i / n, *f), **g)
        if T is not None: a, dy = words(i, n); im = comp(im, T, a, dy)
        yield im

def s_fire():
    t = text_layer([('It starts', PLAY, 190, CREAM, 0, 200), ('with fire.', PLAY, 190, CREAM, 0, 0)], 690)
    yield from simple('crispy_chilli_wings_IMG_1298', 4.86, 4, (1.12, 1.0), g=dict(exp=.96, sat=1.12, bloom=.1), r=dict(stab=False), text=t)
def s_flambe(): yield from simple('IMG_0515', 1.55, 3, (1.0, 1.10), (.5, .42), g=dict(exp=1.05, wb=(1.03, .98, 1.0)))
def s_chops():  yield from simple('IMG_0674', 2.2, 3, (1.0, 1.08), (.5, .6), g=dict(exp=1.06))
def s_tikka():  yield from simple('IMG_0646', 10.0, 3, (1.0, 1.06), r=dict(cx=.40), g=dict(exp=1.02, wb=(1.0, .97, 1.02), sat=1.02))
def s_tadka():  yield from simple('IMG_0836', 2.1, 3, (1.0, 1.07), (.5, .45), r=dict(cx=.55), g=dict(exp=1.08))

SH = 640  # triptych strip height, landscape clips at native sharpness
def s_trip():
    n = 8 * B
    lay = [  # strip, on-beat, clip, start, crop-y, grade
        (0, 0, 'IMG_0915_1', 6.5, .4, dict(exp=1.12, wb=(1.02, .98, 1.0))),
        (1, 1/3, 'paneer_wok', 4.3, .5, dict(exp=1.05, wb=(1.0, .99, 1.0))),
        (2, 2/3, 'IMG_0834_9', 3.4, .5, dict(exp=1.12, wb=(1.03, .97, 1.02))),
        (0, 4, 'IMG_0832', 0.0, .5, dict(exp=1.06, wb=(1.02, .98, 1.0))),
        (1, 5, 'IMG_0912', 1.9, .5, dict(exp=1.12, wb=(1.02, .98, 1.0))),
        (2, 6, 'crispy_chilli_wings_IMG_1302', 21.6, .4, dict(exp=1.1, wb=(1.03, .98, 1.02))),
    ]
    clips = []
    for j, (s, b, nm, ss, cy, g) in enumerate(lay):
        end = next((q[1] for q in lay[j + 1:] if q[0] == s), 8)
        b, end = round(b * B), round(end * B)
        clips.append((s, b, end, read(nm, ss, end - b, W, SH, cy=cy, k=f't{j}'), g))
    can = np.zeros((H, W, 3), np.float32) + np.float32([4, 12, 36])
    for i in range(n):
        for s, a, e, fr, g in clips:
            if a <= i < e:
                t = i - a; im = grade(zoom(fr[t], 1.10 - .10 * ease(t / 14) + .04 * t / (e - a)), **g)
                y0 = s * SH; wipe = ease((t + 2) / 8); w_ = int(W * wipe)   # strip opens sideways on the beat
                if s % 2 == 0: can[y0:y0 + SH, :w_] = im[:, :w_]
                else: can[y0:y0 + SH, W - w_:] = im[:, W - w_:]
        f = can.copy()
        for y in (SH, 2 * SH): f[y - 2:y + 2] = np.float32(GOLD)
        yield f

def s_garnish(): yield from simple('professional_video', 2.95, 3, (1.0, 1.05), r=dict(stab=False), g=dict(exp=1.02, wb=(1.0, .98, 1.0)))
def s_cream():   yield from simple('IMG_0527', 14.9, 3, (1.0, 1.08), (.5, .45), r=dict(cx=.5, speed=1.25), g=dict(exp=1.03, wb=(1.02, .97, 1.0), sat=1.1))
def s_table():
    t = text_layer([('Served sizzling.', PLAY, 126, CREAM, 0, 0)], 300)
    yield from simple('IMG_0532', 3.35, 5, (1.0, 1.05), (.5, .75), r=dict(cx=.72, speed=1.35, stab=False), g=dict(exp=.93, wb=(1.05, .985, .90), sat=1.16, deyel=.75, bloom=.06), text=t)
def s_grill():   yield from simple('IMG_0986', 0.0, 3, (1.0, 1.07), (.5, .5), r=dict(cx=.45), g=dict(exp=1.03, wb=(1.0, .98, 1.0)))
def s_wings():   yield from simple('crispy_chilli_wings_IMG_1305', 1.0, 2, (1.28, 1.36), (.42, .5), g=dict(exp=.98, wb=(1.03, .98, .98), deyel=.8, bloom=.04))
def s_spread():  # overhead banquet: slow turn and pull back
    n = 4 * B; im = cv2.cvtColor(cv2.imread(os.path.join(A, 'IMG_0586.jpeg')), cv2.COLOR_BGR2RGB)
    im = cv2.rotate(im, cv2.ROTATE_90_CLOCKWISE); h, w = im.shape[:2]; base = H / h
    for i in range(n):
        t = smooth(i / (n - 1)); z = base * (1.75 - .62 * t); rot = 9 - 9 * t
        M = cv2.getRotationMatrix2D((w * .5, h * .5), rot, z); M[0, 2] += W / 2 - w * .5; M[1, 2] += H / 2 - h * .5
        f = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        yield grade(f, 1.04, sat=1.06, bloom=.06)

def s_end():
    n = 6 * B; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.clip(1 - np.hypot((xx - W / 2) / W, (yy - 860) / H * 1.2) * 1.5, 0, 1)[..., None]
    bg = np.float32([4, 12, 38]) + np.float32([12, 24, 62]) * g ** 1.3
    pl = Image.open(os.path.join(ROOT, 'brand', 'logo_plaque.png')).convert('RGBA'); pl = pl.resize((900, int(900 * pl.height / pl.width)), Image.LANCZOS)
    L1 = Image.new('RGBA', (W, H)); L1.alpha_composite(pl, (90, 800)); L1 = arr(L1)
    L2 = arr(text_layer([('Proper pub. Proper desi.', PLAY, 80, CREAM, 0, 0)], 1040))
    L3 = arr(text_layer([('36 DERRY ST, WOLVERHAMPTON', BARL, 56, GOLD, 5, 84), ('01902 352027', BARL, 56, GOLD, 5, 0)], 1220))
    r = np.random.default_rng(4); em = [(r.uniform(0, W), r.uniform(0, H), r.uniform(.6, 2.6), r.uniform(1.2, 3.6), r.uniform(0, 6.28)) for _ in range(70)]
    for i in range(n):
        f = bg.copy(); can = np.zeros((H // 2, W // 2), np.float32)
        for x, y, v, s, ph in em:  # embers rising from the fire
            yy_ = (y - i * v * 2.2) % (H + 40) - 20; xx_ = x + 16 * math.sin(i * .05 + ph)
            cv2.circle(can, (int(xx_ / 2 * 8), int(yy_ / 2 * 8)), int(s * 4), float(.35 + .45 * abs(math.sin(i * .09 + ph))), -1, cv2.LINE_AA, 3)
        can = cv2.GaussianBlur(can, (0, 0), 1.2) + cv2.GaussianBlur(can, (0, 0), 6) * .9
        f += cv2.resize(can, (W, H))[..., None] * np.float32([255, 150, 50])
        x = (i / 34 - .15) * W * 1.5; sheen = np.exp(-((xx + (yy - 880) * .5 - x) / 90) ** 2)[..., None] * .55
        a = ease((i + 1) / 10); m = L1[..., 3:] * a; f = f * (1 - m) + np.clip(L1[..., :3] + sheen * np.float32([1, .9, .6]), 0, 1) * 255 * m
        f = comp(f, L2, ease((i - 14) / 14), 18 * (1 - ease((i - 14) / 14))); f = comp(f, L3, ease((i - 30) / 14))
        yield f

SHOTS = [s_fire, s_flambe, s_chops, s_tikka, s_tadka, s_trip, s_garnish, s_cream, s_table, s_grill, s_wings, s_spread, s_end]
def render(j):
    out = os.path.join(WORK, f'seg_{j:02d}.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n = 0; r = np.random.default_rng(j).uniform(-.5, .5, (H, W, 1)).astype(np.float32)  # dither only, stops banding, not visible grain
    for f in SHOTS[j](): p.stdin.write(np.clip(f + r + .5, 0, 255).astype(np.uint8).tobytes()); n += 1
    p.stdin.close(); p.wait(); return j, n

if __name__ == '__main__':
    todo = [int(x) for x in sys.argv[1:]] or range(len(SHOTS))
    with Pool(4) as pool:
        for j, n in pool.imap_unordered(render, todo, 1): print(SHOTS[j].__name__, n, flush=True)
    lst = os.path.join(WORK, 'l.txt'); open(lst, 'w').write(''.join(f"file '{WORK}/seg_{j:02d}.mp4'\n" for j in range(len(SHOTS))))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '18M', '-bufsize', '36M', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', OUT], check=True)
