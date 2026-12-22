"""Sound for fire_to_table_film.py. Real kitchen audio (only clips checked free of voices/radio) + deep hits on the cuts.
python fire_to_table_sound.py [music.mp3]  -> output/builders_arms_fire_to_table{,_silent}.mp4   (music optional, starts at 0s, 100 BPM)"""
import os, sys, subprocess
import numpy as np
from scipy.signal import butter, sosfiltfilt
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000; BEAT = .6; N = 30 * SR
PIC = f'{R}/output/_fire_to_table_picture.mp4'; OUT = f'{R}/output/builders_arms_fire_to_table'
if not os.path.exists(PIC): os.rename(OUT + '_silent.mp4', PIC)  # picture not kept in git: reuse the silent version
mix = np.zeros((N, 2)); rng = np.random.default_rng(2)
def load(f, ss, d):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-t', str(d), '-i', f'{R}/{f}', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], stdout=-1, check=True).stdout, np.float32).astype(float)
    return x
def filt(x, lo, hi): return sosfiltfilt(butter(3, [lo, hi], 'band', fs=SR, output='sos'), x)
def add(x, t, db, pan=0, fi=.03, fo=.12):
    x = x.copy(); a, b = int(fi * SR), int(fo * SR); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b)
    i = int(t * SR); x = x[:N - i] * 10 ** (db / 20)
    mix[i:i + len(x), 0] += x * (1 - max(0, pan)); mix[i:i + len(x), 1] += x * (1 + min(0, pan))
def kitchen(f, ss, d, t, db, lo=180, hi=13000, **k):
    x = filt(load('assets/' + f + '.mp4', ss, d), lo, hi); add(x / (np.sqrt((x ** 2).mean()) + 1e-9), t, db, **k)
def boom(t, db, f0=95, f1=38, d=1.3, slap=.25):  # deep cinematic hit
    s = np.arange(int(d * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-s * 16)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s * 3.6)
    x = np.tanh(x * 1.8) + slap * filt(rng.normal(size=len(s)), 700, 5000) * np.exp(-s * 45); add(x, t, db, fi=.001)
def riser(t0, t1, db):
    n = int((t1 - t0) * SR); s = np.linspace(0, 1, n); add(filt(rng.normal(size=n), 500, 9000) * s ** 3, t0, db, fo=.02)
b = lambda k: k * BEAT
whoosh = load('audio/flambe_whoosh.mp3', 0, 2); whoosh /= np.abs(whoosh).max()
add(whoosh, 0, -4); add(whoosh, b(4) - .1, -7, -.2)
kitchen('crispy_chilli_wings_IMG_1298', 4.9, 2.4, 0, -25); kitchen('IMG_0515', 1.55, 1.8, b(4), -24)
sz = lambda t0, t1, db, ss=0: [kitchen('IMG_0524', (ss + i * .9) % 1.4, min(2.4, t1 - t), t, db, fi=.25, fo=.35, pan=(-.25, .25)[i % 2]) for i, t in enumerate(np.arange(t0, t1 - .7, 1.9))]
sz(b(7), b(16), -27); sz(b(13), b(16), -26, .5)
kitchen('IMG_0915_1', 6.5, 4.8, b(16), -25, pan=-.3); kitchen('IMG_0834_9', 3.4, 4.6, b(16) + .4, -25, pan=.3)
sz(b(24), b(30), -29); sz(b(30), b(38), -23); sz(b(38), b(44), -30)
for k in (0, 4, 7, 10, 13): boom(b(k), -8)
for k in (16, 24, 27, 30, 35, 38, 40): boom(b(k), -7)
for k in (16 + 1/3, 16 + 2/3, 20, 21, 22): boom(b(k), -13, 140, 60, .5, .5)
for k in range(5, 40): 
    if k not in (7, 10, 13, 16, 20, 21, 22, 24, 27, 30, 35, 38): boom(b(k), -20, 70, 42, .4, .05)  # heartbeat
riser(b(14.5), b(16), -20); riser(b(28.5), b(30), -20); riser(b(42), b(44), -18)
boom(b(44), -3, 110, 34, 3.2, .3); add(whoosh, b(44), -12)
if len(sys.argv) > 1:
    m = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], stdout=-1).stdout, np.float32).reshape(-1, 2)[:N]
    mix *= .45; mix[:len(m)] += m
mix[-int(.8 * SR):] *= np.linspace(1, 0, int(.8 * SR))[:, None]
mix = np.tanh(mix / np.abs(mix).max() * 1.6)
p = ['ffmpeg', '-v', 'error', '-y', '-i', PIC, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart']
subprocess.run(p + ['-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', OUT + '.mp4'], input=mix.astype(np.float32).tobytes(), check=True)
subprocess.run(p + [OUT + '_silent.mp4'], input=np.zeros((N, 2), np.float32).tobytes(), check=True)
