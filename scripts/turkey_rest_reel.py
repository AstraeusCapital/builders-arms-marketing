"""Tue 29 Dec reel: "Day 5 of turkey?" sad sandwich, "NAH.", then cut-out dishes fly in. 22.5s, 120 BPM (15 frames a beat).
python turkey_rest_reel.py [shot numbers] -> output/builders_arms_give_turkey_a_rest{,_silent}.mp4"""
from fire_to_table_film import *
import fire_to_table_film as ft
from nye_countdown import vid, ANTON, NAVY, BLUE, GOLDC, CRM
RED = (214, 40, 32); BT = 15
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def big(rows, y0, h, gap=26, col=CRM, sh=NAVY, wmax=960):
    """Stacked Anton words, each stretched to one width, with a hard drop shadow."""
    im = Image.new('RGBA', (W, H)); y = y0
    for t in rows:
        f = ImageFont.truetype(ANTON, 700); b = f.getbbox(t); g = Image.new('L', (b[2] - b[0], b[3] - b[1])); ImageDraw.Draw(g).text((-b[0], -b[1]), t, font=f, fill=255)
        w = min(wmax, round(g.width * h / g.height * 1.3)); g = g.resize((w, h), Image.LANCZOS); x = (W - w) // 2
        for k in range(12, 0, -1): im.paste(Image.new('RGBA', g.size, sh + (255,)), (x + k, y + k), g)
        im.paste(Image.new('RGBA', g.size, col + (255,)), (x, y), g); y += h + gap
    return im
def rays(c1, c2, i, cy=1180):
    a = np.arctan2(yy - cy, xx - 540) + i * .006; s = np.clip(np.sin(a * 14) * 30 + .5, 0, 1)[..., None]
    r = np.exp(-np.hypot(xx - 540, yy - cy) / 900)[..., None]
    return (np.float32(c1) * (1 - s) + np.float32(c2) * s) * (.86 + .3 * r)
class Dish:
    """Cut-out plate with a cream sticker edge and soft shadow."""
    def __init__(s, name, w):
        o = Image.open(os.path.join(A, 'cutouts', name + '.png')).convert('RGBA'); o = o.resize((w, round(o.height * w / o.width)), Image.LANCZOS)
        p = 60; c = Image.new('RGBA', (o.width + 2 * p, o.height + 2 * p)); c.paste(o, (p, p)); r = np.asarray(c).astype(np.float32); al = np.clip((r[..., 3:] / 255 - .25) / .6, 0, 1)
        rgb = np.clip(r[..., :3] * 1.07, 0, 255); e = cv2.GaussianBlur(cv2.dilate(al[..., 0], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))), (0, 0), 1.2)[..., None]
        s.a = e; s.rgb = rgb * al + np.float32(CRM) * (e - e * al)  # premultiplied
    def draw(s, f, x, y, z=1, rot=0):
        h, w = s.a.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, z); M[0, 2] += x - w / 2; M[1, 2] += y - h / 2
        a = cv2.warpAffine(s.a, M, (W, H), flags=cv2.INTER_LINEAR); c = cv2.warpAffine(s.rgb, M, (W, H), flags=cv2.INTER_LINEAR)
        sh = cv2.GaussianBlur(cv2.resize(np.roll(a, (34, 14), (0, 1)), (W // 4, H // 4)), (0, 0), 7); sh = cv2.resize(sh, (W, H))[..., None] * .5
        return f * (1 - sh) * (1 - a[..., None]) + c
def back(t):  # overshoot ease
    t = min(1, max(0, t)); return 1 + 2.4 * (t - 1) ** 3 + 1.4 * (t - 1) ** 2
def pulse(i): return 1 + .035 * math.exp(-(i % BT) / 4)
def s_sad():
    n = 5 * BT; im = np.asarray(Image.open(os.path.join(A, 'ai', 'sad_turkey_sandwich.png')).convert('RGB').resize((W, H), Image.LANCZOS))
    T1 = arr(big(['DAY 5 OF'], 215, 210, col=(28, 32, 44), sh=(196, 198, 202))); T2 = arr(big(['TURKEY?'], 460, 300, col=(28, 32, 44), sh=(196, 198, 202)))
    for i in range(n):
        f = zoom(im, 1.0 + .07 * i / n, .5, .62).astype(np.float32); f = comp(f, T1, 1); yield comp(f, T2, ease((i - 8) / 6), 20 * (1 - ease((i - 8) / 6)))
def s_nah():
    n = 2 * BT; T = np.asarray(big(['NAH.'], 560, 760, wmax=1000)); 
    for i in range(n):
        z = 1 + 1.6 * (1 - ease((i + 1) / 6)) + .02 * i / n; j = 14 * math.exp(-max(0, i - 5) / 4) * (i >= 5); dx, dy = j * math.sin(i * 2.4), j * math.cos(i * 3.1)
        M = np.float32([[z, 0, 540 - z * 540 + dx], [0, z, 960 - z * 960 + dy]]); t = cv2.warpAffine(T, M, (W, H)).astype(np.float32) / 255
        f = comp(rays(RED, (190, 28, 24), i, 960), t, 1); yield f + (255 - f) * max(0, .8 - .27 * i)
def dish(name, w, rows, c1, c2, col, sh, side, yc=1290, sub=None):
    n = 4 * BT; D = Dish(name, w); hh = 250 if len(rows) == 2 else 190; T = arr(big(rows, 190, hh, col=col, sh=sh))
    for i in range(n):
        f = rays(c1, c2, i, yc); k = ease((i + 1) / 7); f = comp(f, T, k, -90 * (1 - k))
        b = back((i + 1) / 13); x = 540 + side * 1250 * (1 - b); r = side * -55 * (1 - b) + side * (3 - 6 * i / n); f = D.draw(f, x, yc + 8 * math.sin(i * .16), (.98 + .05 * i / n) * pulse(i), r)
        yield f + (255 - f) * max(0, .5 - .2 * i)
def s_grill(): yield from dish('mixed_grill', 930, ['MIXED', 'GRILL'], GOLDC, (226, 160, 24), NAVY, CRM, 1)
def s_sp():    yield from dish('salt_pepper_chicken', 940, ['SALT & PEPPER', 'CHICKEN'], BLUE, (2, 28, 150), CRM, (2, 14, 70), -1)
def s_chips(): yield from dish('cheesy_chilli_chips', 940, ['CHEESY', 'CHILLI CHIPS'], RED, (190, 28, 24), CRM, (96, 10, 8), 1)
def s_four():  yield from dish(*FOUR)
def punch(it):
    for i, f in enumerate(it): f = zoom(f.astype(np.float32), 1 + .22 * (1 - ease((i + 1) / 8))); yield f + (255 - f) * max(0, .4 - .14 * i)
def s_v1(): yield from punch(vid('IMG_0677', 1.2, 2 * BT, g=dict(exp=1.08, wb=(1.03, .97, 1), sat=1.05)))
def s_v2(): yield from punch(vid('IMG_0518', 3.95, 2 * BT, (1.0, 1.05), cx=.55, stab=False, g=dict(exp=1.05, wb=(1.05, .93, .98), sat=1.08)))
def s_v3(): yield from punch(vid('IMG_0674', 2.4, 2 * BT, g=dict(exp=.96)))
def s_v4(): yield from punch(vid('IMG_0983', 4.5, 2 * BT, cx=.5, g=dict(exp=1.05)))
def s_all():
    n = 6 * BT; Ds = [Dish(k, 560) for k in ('mixed_grill', 'salt_pepper_chicken', 'cheesy_chilli_chips', FOUR[0])]
    T = arr(big(['GIVE THE TURKEY', 'A REST.'], 170, 215, col=NAVY, sh=CRM)); P = [(325, 900), (750, 1080), (325, 1320), (745, 1530)]
    for i in range(n):
        f = rays(GOLDC, (226, 160, 24), i, 1220); k = ease((i + 1) / 7); f = comp(f, T, k, -90 * (1 - k))
        for q, (D, (px, py)) in enumerate(zip(Ds, P)):
            b = back((i - q * 7 + 1) / 11); s = -1 if q % 2 == 0 else 1
            if i >= q * 7: f = D.draw(f, px + s * 900 * (1 - b), py + 7 * math.sin(i * .15 + q), pulse(i) * .98, s * 40 * (1 - b) + 4 * math.sin(i * .07 + q))
        yield f
def s_end():
    n = 8 * BT; pl = Image.open(os.path.join(ROOT, 'brand', 'logo_plaque.png')).convert('RGBA'); pl = pl.resize((820, round(820 * pl.height / pl.width)), Image.LANCZOS)
    L = Image.new('RGBA', (W, H)); L.alpha_composite(pl, (130, 300)); L = arr(L); D = Dish('mixed_grill', 920)
    A1 = arr(text_layer([('Come and eat properly.', PLAY, 90, CREAM, 0, 0)], 555)); A2 = arr(text_layer([('OPEN TUESDAY 29 DECEMBER', ANTON, 82, GOLDC, 1, 0)], 705))
    A3 = arr(text_layer([('36 DERRY ST, WOLVERHAMPTON', BARL, 54, CREAM, 5, 76), ('01902 352027', BARL, 54, CREAM, 5, 0)], 845))
    for i in range(n):
        f = rays((5, 20, 66), (7, 27, 88), i, 1450); b = back((i + 1) / 12)
        f = comp(f, L, ease((i + 1) / 8)); 
        for T, t0 in ((A1, 8), (A2, 15), (A3, 23)): k = ease((i - t0) / 8); f = comp(f, T, k, 24 * (1 - k))
        f = D.draw(f, 540, 1380 + 800 * (1 - b), 1 + .03 * i / n, -3 + 5 * i / n); yield f + (255 - f) * max(0, .6 - .2 * i)
FOUR = ('naan', 900, ['HOT, FRESH', 'NAAN'], (8, 30, 96), (5, 20, 68), GOLDC, (2, 8, 30), -1)
ft.SHOTS[:] = SH = [s_sad, s_nah, s_grill, s_v1, s_sp, s_v2, s_chips, s_v3, s_four, s_v4, s_all, s_end]
def sound(pic, out, L):
    c = np.cumsum([0] + L) / 30 * 1000; t = [int(c[k]) for k in (1, 2, 4, 6, 8, 10, 11)]; n = len(t); d = c[-1] / 1000
    fc = (f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0.25:2.75,asetpts=PTS-STARTPTS,volume=2,afade=t=out:st=2.2:d=0.25[v];[2:a]aresample=48000,adelay={t[0]}|{t[0]}[m];[3:a]aresample=48000,asplit={n}" + ''.join(f'[w{k}]' for k in range(n)) + ';'
          + ''.join(f"[w{k}]volume={.9 if k == 0 else .4},adelay={max(0, x - 100)}|{max(0, x - 100)}[q{k}];" for k, x in enumerate(t)) + '[v][m]' + ''.join(f'[q{k}]' for k in range(n))
          + f"amix=inputs={n + 2}:normalize=0:duration=longest,atrim=0:{d},afade=t=out:st={d - 1}:d=1,loudnorm=I=-14:TP=-1.5:LRA=11[o]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pic, '-i', f'{ROOT}/audio/sad_violin_scratch.mp3', '-i', f'{ROOT}/audio/desi_party_120bpm.mp3', '-i', f'{ROOT}/audio/flambe_whoosh.mp3', '-filter_complex', fc, '-map', '0:v', '-map', '[o]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', str(d), '-movflags', '+faststart', out], check=True)
if __name__ == '__main__':
    with Pool(4) as pool:
        for j, n in pool.imap_unordered(ft.render, [int(x) for x in sys.argv[1:]] or [11, 10, 0, 2, 4, 6, 8, 1, 3, 5, 7, 9], 1): print(SH[j].__name__, n, flush=True)
    lst = os.path.join(WORK, 'l.txt'); open(lst, 'w').write(''.join(f"file '{WORK}/seg_{j:02d}.mp4'\n" for j in range(len(SH))))
    pic = os.path.join(ROOT, 'output', 'builders_arms_give_turkey_a_rest_silent.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-maxrate', '16M', '-bufsize', '32M', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-movflags', '+faststart', pic], check=True)
    sound(pic, os.path.join(ROOT, 'output', 'builders_arms_give_turkey_a_rest.mp4'), [75, 30, 60, 30, 60, 30, 60, 30, 60, 30, 90, 120])
