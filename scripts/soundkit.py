"""Original music and sound effects on the clip's own beat grid: soundfont instruments, drums, clicks and taps made in code, every part set by measured loudness.
Import it from a clip's music script:
    from soundkit import *
    K = Kit(11.5)                                                          # length in seconds
    K.add('tune', 'marimba', [(0.25, 81, .85, .3), ...], -16)              # (start s, MIDI note, velocity 0-1, length s), loudness of the part in LUFS
    K.hits('fx', lambda: switch(True), [(0.25, 1), (2.25, 1)], -20)        # one effect at many times: (start s, gain)
    master(room(K.mix(), .2), 'clip.wav')                                  # a little room, -14 LUFS, peak under -1 dB
Keep the cut times in one file that the picture script and the music script both import: then every cut, click and beat shares a frame.
Balance: tune about -16, chords -22 to -25, bass -20, drums -21 to -32, effects -20 (a start, then have a person listen).
Needs: numpy scipy soundfile pyloudnorm tinysoundfont, and a General MIDI soundfont such as MuseScore_General.sf3 (MIT licence),
named by $SOUNDFONT or by "soundfont" in brand/brand.json. The effects and drums work without a soundfont."""
import os
import numpy as np, scipy.signal as sg, soundfile as sf, pyloudnorm as pyln

SR = 44100
r = np.random.default_rng(7)                    # fixed seed: the same script gives the same file
METER = pyln.Meter(SR)
PROG = dict(piano=0, rhodes=4, celesta=8, glock=9, musicbox=10, vibes=11, marimba=12, guitar=24, upright=32, finger=33, pizz=45, kalimba=108)

def soundfont():
    p = os.environ.get('SOUNDFONT')
    if not p:
        import brand
        p = brand.cfg().get('soundfont'); p = p and brand.path(p)
    if not p or not os.path.exists(p): raise SystemExit('No soundfont: set $SOUNDFONT or "soundfont" in brand/brand.json (MuseScore_General.sf3 works).')
    return p

_synth = None
def synth():
    """One synth for the whole script: loading the soundfont takes seconds. Ringing notes of the last part are cut first."""
    global _synth
    if _synth is None:
        import tinysoundfont as tsf
        q = tsf.Synth(samplerate=SR, gain=0); _synth = q, q.sfload(soundfont())
    q = _synth[0]; q.sounds_off(0); q.generate(SR//10)
    return _synth

def level(x, lufs):
    """Scale a part to an integrated loudness; silence and very short parts pass through."""
    m = METER.integrated_loudness(x)
    return x if not np.isfinite(m) else x*10**((lufs-m)/20)

def pan_(x, pan): return x*[1-max(0, pan), 1+min(0, pan)]

class Kit:
    def __init__(s, dur): s.N = int(SR*dur); s.tr = {}
    def play(s, name, notes):
        q, font = synth(); q.program_select(0, font, 0, PROG[name]); ev = []
        for t, k, v, l in notes:
            v = float(np.clip(v*r.uniform(.93, 1.05), .05, 1)); t = max(0, t); ev += [(t, 1, k, v), (t+l, 0, k, 0)]
        out, pos = [], 0
        def run(n): out.append(np.frombuffer(bytes(q.generate(n)), np.float32).reshape(-1, 2))
        for t, on, k, v in sorted(ev, key=lambda e: (e[0], e[1])):
            n = min(s.N, int(t*SR))-pos
            if n > 0: run(n); pos += n
            q.noteon(0, k, int(127*v)) if on else q.noteoff(0, k)
        if pos < s.N: run(s.N-pos)
        return np.concatenate(out)[:s.N].astype(np.float64)
    def add(s, part, name, notes, lufs, pan=0.):
        if notes: s.tr[part] = s.tr.get(part, 0)+pan_(level(s.play(name, notes), lufs), pan)
    def hits(s, part, wave, times, lufs, pan=0.):
        """wave: an array, or a function called once per hit so no two hits are identical."""
        x = np.zeros((s.N, 2))
        for t, g in times:
            i = int(t*SR); w = wave() if callable(wave) else wave; n = min(len(w), s.N-i)
            if n > 0: x[i:i+n] += (w[:n]*g)[:, None]
        if times: s.tr[part] = s.tr.get(part, 0)+level(pan_(x, pan), lufs)
    def mix(s): return sum(s.tr.values())

env = lambda n, d: np.exp(-np.arange(n)/SR*d)
def bp(x, lo, hi): return sg.sosfilt(sg.butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def noise(n): return r.standard_normal(n)

def switch(on=True):
    """Rocker switch: tiny scrape, hard plastic snap 14 ms later, body thud. Off is a little lower."""
    n = int(.12*SR); x = np.zeros(n); k = int(.014*SR); t = np.arange(n)/SR
    a = bp(noise(n), 2200 if on else 1700, 7600)*env(n, 520); b = bp(noise(n), 900, 3200)*env(n, 260)
    x += .28*a; x[k:] += 1.0*a[:n-k]+.7*b[:n-k]+.9*(np.sin(2*np.pi*(210 if on else 165)*t)*env(n, 90))[:n-k]
    return x/np.abs(x).max()
def tap():
    """Fingertip on paper."""
    n = int(.09*SR); t = np.arange(n)/SR
    x = .8*np.sin(2*np.pi*(150-300*t)*t)*env(n, 70)+.35*bp(noise(n), 500, 2600)*env(n, 150)
    return x/np.abs(x).max()
def kick(): n = int(.28*SR); t = np.arange(n)/SR; return np.sin(2*np.pi*(52*t+1.9*(1-np.exp(-t*38))))*env(n, 13)
def clap(): n = int(.2*SR); return sum(np.r_[np.zeros(int(d*SR)), bp(noise(n), 900, 4200)*env(n, 70)][:n]*g for d, g in ((0, .6), (.011, .7), (.023, 1)))
def hat(): n = int(.07*SR); return bp(noise(n), 6500, 14000)*env(n, 95)

def room(x, wet=.18, dec=6.5):
    """A small synthetic room; larger dec = shorter tail."""
    m = int(.9*SR); ir = r.standard_normal((m, 2))*env(m, dec)[:, None]
    ir = sg.sosfilt(sg.butter(1, [300, 6000], 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir**2).sum(0))
    return x+wet*sg.fftconvolve(x, ir, axes=0)[:len(x)]

def peak(x): return np.abs(sg.resample_poly(x, 4, 1, axis=0)).max()
def master(x, out, lufs=-14., fade=.5):
    f = int(fade*SR); x = x.copy(); x[-f:] *= np.linspace(1, 0, f)[:, None]**1.5
    x = sg.sosfilt(sg.butter(2, 32, 'high', fs=SR, output='sos'), x, axis=0)
    for _ in range(5):
        x = level(x, lufs); pk = peak(x)
        if pk > .84: x = np.tanh(x/.84)*.84 if pk < 1.6 else .84*np.tanh(x/.84*.8)/.8*.9
    x *= min(1, .89/peak(x)); sf.write(out, x, SR, subtype='PCM_16')
    print(f'{out}: {METER.integrated_loudness(x):.1f} LUFS, peak {20*np.log10(peak(x)):.1f} dB')
