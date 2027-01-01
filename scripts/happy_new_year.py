"""Happy New Year 2027: the 0 is a mixed grill sizzler. 16s reel (120 BPM) plus feed and story stills.
python happy_new_year.py stills | python happy_new_year.py [shot numbers]"""
from fire_to_table_film import *
import fire_to_table_film as ft
from nye_countdown import vid, u8, ANTON, NAVY, BLUE, GOLDC, CRM
from turkey_rest_reel import Dish, back, punch, big, rays
BT = 15; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
BG = np.asarray(Image.open(os.path.join(A, 'ai', 'new_year_confetti_bg.png')).convert('RGB').resize((W, H), Image.LANCZOS))
def clean(b):
    """Even out the blue (the picture came with a faint box in it), keep the gold, calm the streamers behind the title."""
    f = b.astype(np.float32); gold = np.clip((f[..., 0] - f[..., 2] * .75 + 4) / 26, 0, 1); gold = np.maximum(gold, cv2.GaussianBlur(cv2.dilate(gold, np.ones((7, 7))), (0, 0), 2)); k = (1 - gold)[..., None]
    sm = lambda v: cv2.GaussianBlur(cv2.resize(v, (W // 4, H // 4)), (0, 0), 42); w = sm(1 - gold)[..., None]; base = cv2.resize(sm(f * k) / np.maximum(w, 1e-3), (W, H)) * 1.12
    out = f * (1 - k) + base * k; m = np.exp(-(((xx - 540) / 520) ** 6 + ((yy - 400) / 130) ** 4))[..., None] * .85; return np.clip(out * (1 - m) + base * m, 0, 255).astype(np.uint8)
BG = clean(BG)
PLQ = Image.open(os.path.join(ROOT, 'brand', 'logo_plaque.png')).convert('RGBA')
def foil(im):
    """Gold foil shading from the layer's own rows."""
    a = np.asarray(im).astype(np.float32) / 255; al = a[..., 3]; rows = np.where(al.max(1) > .5)[0]; s = np.clip((np.arange(H) - rows[0]) / (rows[-1] - rows[0]), 0, 1)
    c = np.stack([np.interp(s, [0, .45, .58, 1], v) for v in ([255, 248, 214, 246], [240, 212, 158, 206], [190, 128, 62, 116])], -1) / 255
    return np.concatenate([np.broadcast_to(c[:, None], (H, W, 3)), al[..., None]], -1).astype(np.float32)
class Digit:
    """Cream number with a chunky gold side."""
    def __init__(s, t, w, h):
        f = ImageFont.truetype(ANTON, 800); b = f.getbbox(t); g = Image.new('L', (b[2] - b[0], b[3] - b[1])); ImageDraw.Draw(g).text((-b[0], -b[1]), t, font=f, fill=255); g = g.resize((w, h), Image.LANCZOS)
        im = Image.new('RGBA', (w + 80, h + 80))
        for k in range(20, 0, -1): im.paste((150 + 3 * (20 - k), 98 + 3 * (20 - k), 16, 255), (40 + k // 2, 40 + k), g)
        o = np.linspace(0, 1, h)[:, None, None]; face = np.broadcast_to(np.float32([255, 250, 236]) * (1 - o) + np.float32([250, 224, 160]) * o, (h, w, 3)).astype(np.uint8)
        im.paste(Image.fromarray(face), (40, 40), g); r = np.asarray(im).astype(np.float32); s.a = r[..., 3] / 255; s.rgb = r[..., :3] * s.a[..., None]
    draw = Dish.draw
def parts(z=1): return [(Digit('2', int(212 * z), int(500 * z)), -396 * z), (Dish('sizzler_zero', int(338 * z)), -98 * z), (Digit('2', int(212 * z), int(500 * z)), 200 * z), (Digit('7', int(200 * z), int(500 * z)), 420 * z)]
CON = np.random.default_rng(11); CON = [(CON.uniform(0, W), CON.uniform(-H, H * .2), CON.uniform(9, 19), CON.uniform(7, 15), CON.uniform(0, 6.28), CON.uniform(.12, .3), CON.choice([0, 1, 2])) for _ in range(90)]
def confetti(f, i, edge=True):
    """Falling gold confetti, kept to the sides so nothing lands on the words."""
    im = np.zeros((H, W, 4), np.float32)
    for x, y, v, s, p, sp, c in CON:
        px = x + 40 * math.sin(p + i * .05); py = (y + v * i) % (H * 1.1) - 60
        if edge and 120 < px < W - 120: continue
        pts = cv2.boxPoints(((px, py), (s * 1.5, max(1.5, s * abs(math.cos(p + i * sp)))), math.degrees(p + i * sp * .6))).astype(np.int32)
        cv2.fillConvexPoly(im, pts, tuple(float(k) / 255 for k in ((255, 214, 110), (222, 164, 44), (255, 242, 206))[c]) + (1.,), cv2.LINE_AA)
    return comp(f, im, 1)
def group(f, P, y, i, t0=0, gap=BT, beat=True):
    for q, (D, dx) in enumerate(P):
        t = i - t0 - q * gap
        if t < 0: continue
        b = back((t + 1) / 11); z = (1 + .03 * math.exp(-(i % BT) / 4)) if beat else 1
        f = D.draw(f, 540 + dx, y - (1 - b) * 1100, z, (1 - b) * 160 + 2.5 * math.sin(i * .09) if q == 1 else (1 - b) * 14)
    return f
def s_words():
    cols = [(GOLDC, (226, 160, 24), NAVY, CRM), (BLUE, (2, 28, 150), CRM, (2, 14, 70)), ((214, 40, 32), (190, 28, 24), CRM, (96, 10, 8))]; Ws = ['HAPPY', 'NEW', 'YEAR']
    for i in range(4 * BT):
        q = min(2, i // BT); c1, c2, col, sh = cols[q]; t = i - q * BT; f = confetti(rays(c1, c2, i, 960), i, False)
        if t == 0 or i == 0: L = [np.asarray(big([w], 330 + 430 * k, 390, col=col, sh=sh)).astype(np.float32) / 255 for k, w in enumerate(Ws[:q + 1])]
        for k, T in enumerate(L):
            if k == q and i: z = 1 + .7 * (1 - ease((t + 1) / 6)); T = cv2.warpAffine(T, np.float32([[z, 0, 540 * (1 - z)], [0, z, (525 + 430 * k) * (1 - z)]]), (W, H))
            f = comp(f, T, 1)
        yield f + (255 - f) * max(0, .5 - .2 * t) * (i > 0)
def s_year():
    P = parts(1.02)
    for i in range(4 * BT): f = group(zoom(BG, 1.0 + .04 * i / 60).astype(np.float32), P, 940, i); yield confetti(f, i)
def food(name, ss, **k):
    g = k.pop('g', {}); z = k.pop('z', (1, 1.05)); f = k.pop('f', (.5, .5)); yield from punch(vid(name, ss, 2 * BT, z, f, g=g, **k))
def f1(): yield from food('IMG_0986', .6, cx=.45, g=dict(exp=1.03, wb=(1, .98, 1)))
def f2(): yield from food('IMG_0931_1', 4.35, z=(1.12, 1.18), f=(.5, .75), g=dict(exp=1.08, wb=(1.03, .98, .97)))
def f3(): yield from food('IMG_0836', 2.1, cx=.55, g=dict(exp=1.08))
def f4(): yield from food('IMG_2880', 10.72, stab=False, g=dict(exp=1.06, sat=1.1))
def f5(): yield from food('veg_mixed_grill_sizzler', 1.6, z=(1.12, 1.18), stab=False, g=dict(exp=1.04))
def f6(): yield from food('crispy_chilli_wings_IMG_1305', 1.0, z=(1.36, 1.44), f=(.36, .5), g=dict(exp=.98, wb=(1.03, .98, .98), deyel=.8, bloom=.04))
def layers():
    w = 640; pl = PLQ.resize((w, round(w * PLQ.height / PLQ.width)), Image.LANCZOS); L = Image.new('RGBA', (W, H)); L.alpha_composite(pl, ((W - w) // 2, 1205))
    return (arr(shadowed(text_layer([('Happy New Year', PLAY, 132, CREAM, 0, 0)], 300))), arr(text_layer([('from all of us at', PLAY, 64, CREAM, 0, 0)], 1095)), arr(L),
            arr(text_layer([("NEW YEAR'S DAY, FRIDAY 1 JANUARY", BARL, 56, CREAM, 3, 0)], 1385)), arr(text_layer([('OPEN FROM 3PM', ANTON, 118, GOLDC, 2, 0)], 1460)), arr(text_layer([('36 DERRY ST, WOLVERHAMPTON   01902 352027', BARL, 42, CREAM, 2, 0)], 1625)))
def s_end():
    P = parts(.92); L = layers(); n = 12 * BT
    for i in range(n):
        f = zoom(BG, 1.05 - .05 * i / n).astype(np.float32); f = comp(f, L[0], ease((i + 1) / 8)); f = group(f, P, 800, i, 4, 3)
        for T, t0 in zip(L[1:], (30, 37, 60, 67, 82)): k = ease((i - t0) / 8); f = comp(f, T, k, 20 * (1 - k))
        f = confetti(f, i + 60); yield f + (255 - f) * max(0, .6 - .2 * i)
def stills():
    f = comp(BG.astype(np.float32), layers()[0], 1); f = group(f, parts(.92), 800, 900, beat=False)
    for T in layers()[1:]: f = comp(f, T, 1)
    Image.fromarray(u8(f)).save(os.path.join(ROOT, 'output', 'builders_arms_happy_new_year_story.jpg'), quality=95)
    full = BG.astype(np.float32)  # 4:5 cut: top corners plus the settled confetti
    m = np.clip((np.arange(1350) - 960) / 160, 0, 1)[:, None, None]; bg = full[200:1550] * (1 - m) + full[455:1805] * m
    f2_ = np.zeros((H, W, 3), np.float32); f2_[285:1635] = bg; f = comp(f2_, layers()[0], 1, 45); f = group(f, parts(.84), 770, 900, beat=False)
    for T, dy in zip(layers()[1:], (-78, -93, -113, -120, -130)): f = comp(f, T, 1, dy)
    Image.fromarray(u8(f[285:1635])).save(os.path.join(ROOT, 'output', 'builders_arms_happy_new_year_feed.jpg'), quality=95)
ft.SHOTS[:] = SH = [s_words, s_year, f1, f2, f3, f4, f5, f6, s_end]
if __name__ == '__main__':
    if sys.argv[1:] == ['stills']: stills(); sys.exit()
    with Pool(4) as pool:
        for j, n in pool.imap_unordered(ft.render, [int(x) for x in sys.argv[1:]] or [8, 0, 1, 2, 3, 4, 5, 6, 7], 1): print(SH[j].__name__, n, flush=True)
    lst = os.path.join(WORK, 'l.txt'); open(lst, 'w').write(''.join(f"file '{WORK}/seg_{j:02d}.mp4'\n" for j in range(len(SH))))
    out = os.path.join(ROOT, 'output', 'builders_arms_happy_new_year.mp4'); hits = [0, 1900, 4000, 10000]
    fc = ('[1:a]aresample=48000[m];[2:a]aresample=48000,asplit=4[a][b][c][d];' + ''.join(f'[{x}]volume=0.5,adelay={t}|{t}[{x}1];' for x, t in zip('abcd', hits)) + '[3:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.3,adelay=10000|10000[e1];'
          '[m][a1][b1][c1][d1][e1]amix=inputs=6:normalize=0:duration=longest,atrim=0:16,afade=t=out:st=15.3:d=0.7,loudnorm=I=-14:TP=-1.5:LRA=11[o]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', f'{ROOT}/audio/new_year_bhangra_16s.mp3', '-i', f'{ROOT}/audio/flambe_whoosh.mp3', '-i', f'{ROOT}/audio/nye_fireworks_crowd.mp3', '-filter_complex', fc, '-map', '0:v', '-map', '[o]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-maxrate', '16M', '-bufsize', '32M', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '16', '-movflags', '+faststart', out], check=True)
