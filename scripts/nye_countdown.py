"""New Year's Eve countdown reel: footage plays inside giant numbers, camera flies through them. 29.4s, 100 BPM.
python nye_countdown.py [shot numbers] -> output/builders_arms_nye_countdown{,_silent}.mp4"""
from fire_to_table_film import *
import fire_to_table_film as ft
ANTON = os.path.join(FD, 'anton-latin-400-normal.woff2'); BEBAS = os.path.join(FD, 'bebas-neue-latin-400-normal.woff2')
NAVY, BLUE, GOLDC, CRM = (4, 19, 63), (3, 37, 186), (240, 180, 41), (255, 246, 226)
def sdf(rows, h_total, gap=0, wmax=960):
    """Signed distance field of stacked words, each stretched to the full width. rows: (text, share of height)"""
    im = Image.new('L', (W, H)); y = (H - h_total - gap * (len(rows) - 1)) / 2
    for t, share in rows:
        f = ImageFont.truetype(ANTON, 900); b = f.getbbox(t); g = Image.new('L', (b[2] - b[0], b[3] - b[1])); ImageDraw.Draw(g).text((-b[0], -b[1]), t, font=f, fill=255)
        h = round(h_total * share); w = min(wmax, round(g.width * h / g.height * 1.25)) if len(t) == 1 else wmax
        im.paste(g.resize((w, h), Image.LANCZOS), ((W - w) // 2, round(y))); y += h + gap
    m = np.asarray(im) > 127
    return cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5)
def window(clip, D, bg, line, hold, fly):
    """clip: list of graded float frames. Shows it inside the letters, then flies through."""
    dt = np.where(D > 0, D, 0); yy, xx = np.mgrid[0:H, 0:W]
    py, px = np.unravel_index(np.argmax(dt - .02 * np.hypot(xx - W / 2, yy - H / 2)), D.shape)
    zmax = 1.9 * np.hypot(W, H) / max(D[py, px], 1)
    for i, f in enumerate(clip):
        if i >= hold + fly: yield f; continue
        pop = 1 + .16 * (1 - ease((i + 2) / 8)) + .05 * i / hold
        if i < hold: z, cx, cy = pop, W / 2, H / 2; M = np.float32([[z, 0, cx - z * cx], [0, z, cy - z * cy]])
        else:
            t = (i - hold + 1) / fly; z = 1.05 * (zmax / 1.05) ** (t ** 1.7); k = smooth(t)
            ox, oy = px + (W / 2 - px) * k, py + (H / 2 - py) * k; M = np.float32([[z, 0, ox - z * px], [0, z, oy - z * py]])
        d = cv2.warpAffine(D.astype(np.float32), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * z
        a = np.clip(d + .5, 0, 1)[..., None]; e = np.clip(7 - np.abs(d + 5) + .5, 0, 1)[..., None]
        yield (f * a + np.float32(bg) * (1 - a)) * (1 - e) + np.float32(line) * e
def vid(name, ss, n, z=(1, 1.06), f=(.5, .5), g={}, **r):
    fr = read(name, ss, n, k='nye', **r)
    return [grade(zoom(fr[i], z[0] + (z[1] - z[0]) * i / n, *f), **g) for i in range(n)]
def photo(name, n, cx, cy, w0, w1, rot0=0, rot1=0, turn=False, g={}):
    """Slow move over a photo: view w0 px wide easing to w1 px wide."""
    im = cv2.cvtColor(cv2.imread(os.path.join(A, name)), cv2.COLOR_BGR2RGB)
    if turn: im = cv2.rotate(im, cv2.ROTATE_90_CLOCKWISE)
    out = []
    for i in range(n):
        t = smooth(i / (n - 1)); w = w0 + (w1 - w0) * t; M = cv2.getRotationMatrix2D((cx, cy), rot0 + (rot1 - rot0) * t, W / w); M[0, 2] += W / 2 - cx; M[1, 2] += H / 2 - cy
        out.append(grade(cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), **g))
    return out
HO, FL = 26, 16
def c_hook(): yield from window(vid('IMG_1658', .3, 72, stab=False, g=dict(exp=1.25, sat=.8, wb=(1, 1, 1.04))), sdf([('BYE', .32), ('BYE', .32), ('2026', .36)], 1330, 44), NAVY, GOLDC, 54, 18)
def num(d, clip, bg, line): yield from window(clip, sdf([(d, 1)], 1240, wmax=860), bg, line, HO, FL)
def c5(): yield from num('5', vid('IMG_2880', 5.0, 108, stab=False, g=dict(exp=1.06, sat=1.1)), GOLDC, NAVY)
def c4(): yield from num('4', vid('IMG_1654', .5, 108, cx=.24, speed=.85, g=dict(exp=.96, sat=.74, bloom=.05)), NAVY, GOLDC)
def c3(): yield from num('3', vid('IMG_0540', 2.05, 108, (1.0, 1.04), (.5, .7), cx=.545, stab=False, g=dict(exp=1.02, wb=(1.03, .99, .86), sat=1.02, deyel=.3, bloom=.05)), BLUE, CRM)
def c2(): yield from num('2', photo('image_4.jpg', 108, 712, 1150, 1130, 1010, 3, -2, g=dict(exp=1.08, bloom=.06)), GOLDC, NAVY)
def c1(): yield from num('1', photo('IMG_0608.jpeg', 144, 540, 720, 640, 800, -8, 0, True, g=dict(exp=1.04, sat=1.08, bloom=.05)), NAVY, GOLDC)
def c_bar():
    n = 72; cl = vid('IMG_1657', .5, n, (1.0, 1.08), cx=.36, g=dict(exp=1.0, sat=.74, bloom=.05))
    T = arr(shadowed(text_layer([('See in 2027', PLAY, 158, CREAM, 0, 178), ('with us.', PLAY, 158, CREAM, 0, 0)], 215)))
    top = np.clip(1 - (np.arange(H) - 470) / 330, 0, 1)[:, None, None] * .93
    for i in range(n):
        a, dy = words(i, n, 4, 12, 1); f = cl[i] * (1 - top) + np.float32(NAVY) * top; yield comp(f, T, a, dy)
def c_end():
    n = 162; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); g = np.exp(-(((xx - 540) / 620) ** 2 + ((yy - 900) / 760) ** 2))[..., None]
    bg = np.float32([4, 12, 40]) + np.float32([8, 22, 74]) * g; r = np.random.default_rng(7)
    B_ = [(0, 540, 420, 1.1), (18, 210, 620, .8), (36, 870, 560, .85), (54, 330, 330, .75), (72, 540, 400, 1.5), (76, 170, 950, .9), (80, 920, 900, .9), (98, 760, 300, .9), (114, 250, 360, .9), (128, 860, 1735, .5), (134, 220, 1745, .5)]
    P = []
    for t0, x, y, s in B_:
        m = int(230 * s); an = r.uniform(0, 6.283, m); sp = (r.uniform(.25, 1, m) ** .5) * 25 * s; P.append((t0, x, y, np.cos(an) * sp, np.sin(an) * sp, r.uniform(.6, 1, m), np.float32([255, 196, 84]) if r.random() < .65 else np.float32([255, 238, 205])))
    pl = Image.open(os.path.join(ROOT, 'brand', 'logo_plaque.png')).convert('RGBA'); pl = pl.resize((620, round(620 * pl.height / pl.width)), Image.LANCZOS)
    L0 = Image.new('RGBA', (W, H)); L0.alpha_composite(pl, (230, 500)); L0 = arr(L0)
    L1 = text_layer([("New Year's", PLAY, 190, GOLD, 0, 196), ('Eve', PLAY, 190, GOLD, 0, 0)], 660); al = np.asarray(L1)[..., 3]
    s = np.clip(((yy - 690) % 196) / 170, 0, 1); foil = np.stack([np.interp(s, [0, .45, .58, 1], c) for c in ([255, 246, 212, 246], [238, 210, 156, 206], [182, 126, 60, 116])], -1)
    L1 = np.concatenate([foil / 255, al[..., None] / 255], -1).astype(np.float32); L1 = np.asarray(L1)
    L2 = arr(text_layer([('THURSDAY 31 DECEMBER', BARL, 66, CREAM, 6, 0)], 1105)); L3 = arr(text_layer([('OPEN FROM 3PM', ANTON, 128, GOLDC, 2, 0)], 1185))
    L4 = arr(text_layer([('36 DERRY ST, WOLVERHAMPTON', BARL, 50, GOLD, 5, 70), ('01902 352027', BARL, 50, GOLD, 5, 0)], 1405))
    for i in range(n):
        can = np.zeros((H // 2, W // 2, 3), np.float32)
        for t0, x, y, vx, vy, br, col in P:
            t = i - t0
            if not 0 <= t < 48: continue
            for tr in range(6):
                q = max(0, t - tr * 1.1); k = (1 - .93 ** q) / .07; px, py = x + vx * k, y + vy * k + .10 * q * q; fd = (1 - t / 48) ** .8 * (1 - tr / 6)
                for a, b_, c in zip(px, py, br): cv2.circle(can, (int(a * 4), int(b_ * 4)), int((2.7 - tr * .36) * 8), tuple(float(v * fd * c / 255) for v in col), -1, cv2.LINE_AA, 3)
            if t < 6: h = np.zeros((H // 2, W // 2), np.float32); cv2.circle(h, (int(x / 2), int(y / 2)), 16, 1, -1); can += cv2.GaussianBlur(h, (0, 0), 22)[..., None] * col / 255 * (5 - .8 * t)
        glow = cv2.GaussianBlur(can, (0, 0), 7) * 2.6 + cv2.GaussianBlur(can, (0, 0), .9) * 1.7
        f = bg + cv2.resize(glow, (W, H)) * 255
        txtdim = np.exp(-(((xx - 540) / 560) ** 6 + ((yy - 960) / 560) ** 6))[..., None] * .5; f = f * (1 - txtdim) + bg * txtdim
        f = comp(f, L0, ease((i + 1) / 10)); f = comp(f, L1, ease((i + 1) / 10))
        for L, t0 in ((L2, 36), (L3, 72), (L4, 84)): f = comp(f, L, ease((i - t0 + 1) / 8), 0)
        if i < 6: f = f + 255 * (1 - i / 6) * .8
        yield f
ft.SHOTS[:] = SH = [c_hook, c5, c4, c3, c2, c1, c_bar, c_end]
def sound(pic, out):
    """Edit the track so the drop lands on the 5 (2.4s), the breakdown on the bar shot (21.6s) and the last hit at 26.4s; add whooshes."""
    fc = ("[1:a]aresample=48000,asplit[a][b];[a]atrim=7.2:16.82,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=9.6:d=0.02[x];[b]atrim=24.0:43.8,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,adelay=9600|9600[y];"
          "[2:a]aresample=48000,volume=0.8,asplit=7" + ''.join(f'[w{k}]' for k in range(7)) + ';'
          + ''.join(f"[w{k}]volume={v},adelay={t}|{t}[q{k}];" for k, (t, v) in enumerate([(0, 1), (1700, .9), (3150, .55), (6750, .55), (10350, .55), (13950, .55), (17550, .7)]))
          + "[x][y]" + ''.join(f'[q{k}]' for k in range(7)) + "amix=inputs=9:normalize=0:duration=longest,atrim=0:29.4,apad=whole_dur=29.4,afade=t=out:st=28.4:d=1,loudnorm=I=-14:TP=-1.5:LRA=11[o]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pic, '-i', f'{ROOT}/audio/nye_bhangra_elevenlabs.mp3', '-i', f'{ROOT}/audio/flambe_whoosh.mp3', '-filter_complex', fc, '-map', '0:v', '-map', '[o]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '29.4', '-movflags', '+faststart', out], check=True)
if __name__ == '__main__':
    todo = [int(x) for x in sys.argv[1:]] or [7, 5, 1, 2, 3, 4, 0, 6]
    with Pool(4) as pool:
        for j, n in pool.imap_unordered(ft.render, todo, 1): print(SH[j].__name__, n, flush=True)
    lst = os.path.join(WORK, 'l.txt'); open(lst, 'w').write(''.join(f"file '{WORK}/seg_{j:02d}.mp4'\n" for j in range(len(SH))))
    pic = os.path.join(ROOT, 'output', 'builders_arms_nye_countdown_silent.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-maxrate', '16M', '-bufsize', '32M', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-movflags', '+faststart', pic], check=True)
    sound(pic, os.path.join(ROOT, 'output', 'builders_arms_nye_countdown.mp4'))
