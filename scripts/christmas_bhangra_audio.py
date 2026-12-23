"""Original festive bhangra soundtrack (synthesised, copyright-free) + real kitchen sound from our own clips,
muxed onto the Christmas reel. Run from repo root: python scripts/christmas_bhangra_audio.py
"""
import os, subprocess, numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.path.join(ROOT, 'output', 'builders_arms_christmas_gastro_reel.mp4')
OUT = os.path.join(ROOT, 'output', 'builders_arms_christmas_gastro_reel_with_sound.mp4')
SR = 48000
rng = np.random.default_rng(5)
DUR = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', VID]))
N = int(DUR * SR) + SR
L = np.zeros(N); R = np.zeros(N)

def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N or j <= i: return
    s = sig[:j - i] * gain
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))

def env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR; e = np.exp(-t / d); k = int(a * SR)
    if k: e[:k] *= np.linspace(0, 1, k)
    return e

def lowpass(x, a):  # one-pole
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x): acc += a * (v - acc); y[i] = acc
    return y

def hp(x, a=0.9): return x - lowpass(x, 1 - a)

# ---------- instruments ----------
def dagga(gain=0.8):  # dhol bass side: pitched boom with downward bend
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 70 + 55 * np.exp(-t * 25)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.16)
    s += 0.25 * rng.normal(0, 1, n) * env(n, 0.0005, 0.012)
    return np.tanh(s * 1.6) * gain

def tilli(gain=1.0):  # dhol treble side: sharp stick slap
    n = int(0.12 * SR); t = np.arange(n) / SR
    s = hp(rng.normal(0, 1, n), 0.6) * env(n, 0.0005, 0.03)
    s += 0.6 * np.sin(2 * np.pi * 420 * t) * env(n, 0.0005, 0.04)
    return s * 0.55 * gain

def bells(gain=1.0):  # sleigh bells: bright jingly noise bursts
    n = int(0.16 * SR); t = np.arange(n) / SR
    s = hp(hp(rng.normal(0, 1, n), 0.5), 0.5) * env(n, 0.004, 0.05)
    for f in (5200, 6900, 8300): s += 0.15 * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * env(n, 0.002, 0.06)
    return s * 0.18 * gain

def pluck(freq, dur=0.5, gain=1.0):  # Karplus-Strong, bright tumbi-ish
    n = int(dur * SR); p = int(SR / freq)
    buf = rng.uniform(-1, 1, p); out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    out += 0.3 * np.sin(2 * np.pi * freq * 2 * np.arange(n) / SR) * env(n, 0.001, 0.08)
    return out * 0.5 * gain

def glock(freq, gain=1.0):  # festive glockenspiel
    n = int(1.2 * SR); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(2 * np.pi * freq * 2.76 * t) * np.exp(-t * 6)) * env(n, 0.001, 0.45)
    return s * 0.22 * gain

def bass(freq, dur, gain=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.tanh(1.5 * (np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(4 * np.pi * freq * t))) * env(n, 0.005, dur * 0.7)
    return s * 0.35 * gain

def whoosh(dur=1.6):  # fire burst: noise swell + rumble
    n = int(dur * SR); t = np.arange(n) / SR
    e = np.minimum(1, t / 0.12) * np.exp(-np.maximum(0, t - 0.12) / 0.5)
    noise = rng.normal(0, 1, n)
    s = lowpass(noise, 0.08) * 2.2 + hp(noise, 0.7) * 0.25 * (0.6 + 0.4 * np.sin(t * 60))
    crackle = np.zeros(n); idx = rng.integers(0, n, 140); crackle[idx] = rng.uniform(-1, 1, 140)
    return (s * e + crackle * np.exp(-t / 1.0) * 0.8) * 0.5

def hz(note):  # note name like 'D5'
    names = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
    return 440 * 2 ** ((names[note[:-1]] + 12 * (int(note[-1]) + 1) - 69) / 12)

# ---------- arrangement ----------
BPM = 104; beat = 60 / BPM; bar = 4 * beat
SW = 2 / 3  # swing: offbeat 8th lands on the triplet
def pos(b, eighth): return b * bar + (eighth // 2) * beat + (eighth % 2) * beat * SW
end = DUR - 0.25
nbars = int(end / bar) + 1
CH = ['D', 'G', 'A', 'D']  # bar roots
RIFF = [['D5', 'F#5', 'A5', 'B5', 'A5', 'F#5', 'E5', 'D5'], ['G5', 'B5', 'A5', 'G5', 'F#5', 'E5', 'D5', 'E5'],
        ['A5', 'C#6', 'B5', 'A5', 'G5', 'F#5', 'E5', 'C#5'], ['D5', 'E5', 'F#5', 'A5', 'B5', 'A5', 'D6', 'D6']]
add(whoosh(), 0.0, 0.9)
add(dagga(1.4), 0.0); add(bells(1.6), 0.0)
for b in range(nbars):
    if b * bar > end - 0.3: break
    root = CH[b % 4]; intro = b < 1
    for e in range(8):
        t = pos(b, e)
        if t > end: break
        if e in (0, 3, 4, 7): add(dagga(1.0 if e in (0, 4) else 0.7), t)  # chaal
        if not intro or e >= 4:
            if e in (1, 2, 5, 6) or e % 2: add(tilli(0.9 if e % 2 else 0.6), t, pan=0.1)
        add(bells(0.9 if e % 2 == 0 else 0.6), t, pan=-0.25)
        if not intro: add(pluck(hz(RIFF[b % 4][e]), 0.45, 1.6 if e % 2 == 0 else 1.2), t, pan=0.2)
    add(bass(hz(root + '2'), bar * 0.95, 1.0), b * bar)
    if b % 2 == 1 or b >= nbars - 3:  # glock sparkle on chord tones
        for k, nt in enumerate([root + '6', ('F#6' if root == 'D' else 'B6' if root == 'G' else 'C#7')]):
            add(glock(hz(nt), 1.4), b * bar + k * beat * 2, pan=-0.3)
# final hit on the end card
add(dagga(1.6), end - 0.9); add(glock(hz('D6')), end - 0.9); add(glock(hz('A6')), end - 0.9); add(bells(1.4), end - 0.9)

def clip_audio(path, ss, dur):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', str(ss), '-t', str(dur), '-i', path, '-vn', '-ac', '1', '-ar', str(SR),
                                   '-f', 'f32le', '-'])
    a = np.frombuffer(raw, np.float32).astype(np.float64)
    a = a / (np.sqrt(np.mean(a ** 2)) + 1e-9) * 0.12
    f = np.ones(len(a)); k = int(0.3 * SR); f[:k] = np.linspace(0, 1, k); f[-k:] = np.linspace(1, 0, k)
    return a * f
# real sound from our own footage, timed to the shots (shot starts: 4.53s sizzler, 11.53s tandoor)
add(clip_audio(os.path.join(ROOT, 'assets', 'tandoori_panner_sizzle.mp4'), 4.6, 2.9), 4.45, 1.0)
add(clip_audio(os.path.join(ROOT, 'assets', 'IMG_0983.mp4'), 1.0, 2.9), 11.45, 0.8)

mix = np.stack([L, R], 1)[:int(DUR * SR)]
fo = int(0.6 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix = np.tanh(mix / (np.abs(mix).max() + 1e-9) * 1.4) * 0.89
tmpwav = OUT + '.wav'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', tmpwav],
               input=mix.astype(np.float32).tobytes(), check=True)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', VID, '-i', tmpwav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', OUT], check=True)
os.remove(tmpwav); print('->', OUT)
