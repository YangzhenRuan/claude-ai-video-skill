#!/usr/bin/env python3
"""Put our real print on a box lid (or any flat panel) in a clip, over the letters the AI drew. Costs no credits.
usage: lid_print.py <in.mp4> <spec.json> <out.mp4>              whole clip
       lid_print.py <in.mp4> <spec.json> <out.png> --still 100  one frame, enlarged, old and new side by side: check this first
spec.json, with frame numbers counted at 24 fps from 1 and all points in pixels of the clip:
{"print": "lid-print.png",                      dark artwork on white; looked up next to the spec, then in the brand folder
 "shots": [{"frames": [1, 135], "ref": 100,     one entry per camera shot; ref = a frame where the panel is sharp and nothing covers it
            "panel": [[96,773],[282,739],[339,857],[140,899]],   panel corners in ref: top left, top right, bottom right, bottom left
            "points": [[341,206,203,777], ...],                  4 or more pairs: x, y in the artwork, then where that spot belongs in ref
            "locked": true,                     camera and box stand still (smoother); leave out if either moves
            "ink": [0.3, 0.35, 0.4],            optional print colour / card colour, for a blank lid; otherwise taken from the old ink
            "reach": 25}]}                      optional, px (default 13): how far past our print old ink is erased; raise it if bits of the AI's letters stay beside ours
Easy points: hat top, both hat sides, foot of the first and last letter. They only need to be within about 5 px; the old ink pulls them into place.
Limits: hands, tape or glare over the panel are painted over, so end the shot before a hand touches the lid. For a lid that is lifted
through a window, track key points by eye every 2-3 frames and mask the hand instead."""
import brand, os
os.environ['OPENBLAS_NUM_THREADS'] = os.environ['VECLIB_MAXIMUM_THREADS'] = '1'
import json, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageFilter

UNIT = [(0, 0), (1, 0), (1, 1), (0, 1)]

def blur(a, s):
    r = max(1, int(3 * s)); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum()
    for ax in (0, 1):
        p = np.pad(a, [(r, r) if x == ax else (0, 0) for x in range(a.ndim)], mode='edge'); n = a.shape[ax]
        a = sum(k[i] * np.take(p, np.arange(i, i + n), axis=ax) for i in range(2 * r + 1))
    return a

def sample(a, x, y):
    h, w = a.shape[:2]; x = np.clip(x, 0, w - 1.001); y = np.clip(y, 0, h - 1.001); i = x.astype(int); j = y.astype(int); u = x - i; v = y - j
    return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v

def homog(src, dst):
    A, b = [], []
    for (x, y), (X, Y) in zip(src, dst):
        A += [[x, y, 1, 0, 0, 0, -X * x, -X * y], [0, 0, 0, x, y, 1, -Y * x, -Y * y]]; b += [X, Y]
    return np.append(np.linalg.lstsq(np.array(A, float), np.array(b, float), rcond=None)[0], 1).reshape(3, 3)

def ap(H, x, y):
    d = H[2, 0] * x + H[2, 1] * y + H[2, 2]; return (H[0, 0] * x + H[0, 1] * y + H[0, 2]) / d, (H[1, 0] * x + H[1, 1] * y + H[1, 2]) / d

def corners(H): return np.array([ap(H, *c) for c in UNIT])
def shift(x, y): return np.array([[1, 0, x], [0, 1, y], [0, 0, 1.]])
def grow(m, n): return np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.MaxFilter(n)), dtype=np.float32) / 255

def load_art(path):
    a = 1 - np.asarray(Image.open(path).convert('L'), dtype=np.float32) / 255; ys, xs = np.where(a > .1)
    x0, y0 = max(xs.min() - 12, 0), max(ys.min() - 12, 0); a = a[y0:ys.max() + 13, x0:xs.max() + 13]; return a / a.max(), x0, y0

# ---- follow the panel -------------------------------------------------------------------------------------------------
def track(folder, ref, panel, frames, sigmas=(5, 2.5, 1.2)):
    """{frame: (H, match 0-1)}; H maps the unit square to the panel. Works outwards from ref."""
    load = lambda i: np.asarray(Image.open(f'{folder}/{i:04d}.png').convert('L'), dtype=np.float32)
    def norm(g, s): g = blur(g, s); m = blur(g, 10); return (g - m) / (m + 12)
    def cut(q): return max(0, int(min(q[0]) - 80)), max(0, int(min(q[1]) - 80)), int(max(q[0]) + 80), int(max(q[1]) + 80)
    H0 = homog(UNIT, panel); t = np.linspace(-.05, 1.05, 80); U, V = (z.ravel() for z in np.meshgrid(t, t))
    x0, y0, x1, y1 = cut(corners(H0).T); R = load(ref)[y0:y1, x0:x1]; X, Y = ap(H0, U, V); T = {s: sample(norm(R, s), X - x0, Y - y0) for s in sigmas}; out = {}
    for seq in ([f for f in frames if f >= ref], [f for f in frames if f < ref][::-1]):
        H, P = H0.copy(), None
        for f in seq:
            x0, y0, x1, y1 = cut(corners(H).T); G = load(f)[y0:y1, x0:x1]; N = {s: norm(G, s) for s in sigmas}; best = None
            guess = H if P is None else H @ np.linalg.inv(P) @ H
            for K in ([H] if P is None else [guess / guess[2, 2], H]):
                for s in sigmas:
                    gy, gx = np.gradient(N[s])
                    for _ in range(15):
                        x, y = ap(K, U, V); d = K[2, 0] * U + K[2, 1] * V + 1; a = sample(gx, x - x0, y - y0) / d; b = sample(gy, x - x0, y - y0) / d
                        J = np.stack([a * U, a * V, a, b * U, b * V, b, -(a * x + b * y) * U, -(a * x + b * y) * V], 1); r = T[s] - sample(N[s], x - x0, y - y0)
                        c = max(4.7 * 1.48 * np.median(abs(r - np.median(r))), .02); w = np.where(abs(r) < c, (1 - (r / c) ** 2) ** 2, 0); A = J.T @ (J * w[:, None])
                        q = np.linalg.solve(A + np.diag(np.diag(A)) * 1e-3 + 1e-9 * np.eye(8), J.T @ (w * r)); K = K + np.append(q, 0).reshape(3, 3)
                        if abs(q[:6]).max() < .02: break
                x, y = ap(K, U, V); e = np.corrcoef(sample(N[2.5], x - x0, y - y0), T[2.5])[0, 1] if np.isfinite(K).all() else -1
                if best is None or e > best[1]: best = (K, e)
            P, H = H, best[0]; out[f] = best
    return out

def smooth(d, s):
    """steady the corners over time (never mix x with y)"""
    ks = sorted(d); A = np.array([corners(d[i]).ravel() for i in ks]); r = max(1, int(3 * s)); w = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); w /= w.sum()
    p = np.pad(A, [(r, r), (0, 0)], mode='edge'); A = sum(w[j] * p[j:j + len(A)] for j in range(2 * r + 1)); return {i: homog(UNIT, a.reshape(4, 2)) for i, a in zip(ks, A)}

# ---- old ink out, real print in ---------------------------------------------------------------------------------------
def old_ink(f):
    """how dark each pixel is against the clean card around it, 0-1"""
    L = f.mean(2); bg = blur(L, 9)
    for _ in range(3): e = (L > bg * .955).astype(np.float32); n = blur(e, 6); bg = np.where(n > .03, blur(L * e, 6) / (n + 1e-4), bg)
    return np.clip((bg - L) / (bg + 1), 0, 1)

def stamp(art, H, shape):
    h, w = shape; Hi = np.linalg.inv(H); out = 0
    for dy in (-.33, 0, .33):
        for dx in (-.33, 0, .33):
            Y, X = np.mgrid[0:h, 0:w].astype(np.float32); u, v = ap(Hi, X + dx, Y + dy); m = (u > 0) & (u < 1) & (v > 0) & (v < 1)
            out = out + np.where(m, sample(art, u * art.shape[1] - .5, v * art.shape[0] - .5), 0)
    return out / 9

def fit(art, H, D):
    """pull the print onto the old ink, so it sits exactly where the AI had it. Returns (H, match 0-1)"""
    h, w = D.shape; AH, AW = art.shape; U, V = (z.ravel() for z in np.meshgrid(np.linspace(-.04, 1.04, 84), np.linspace(-.04, 1.04, 56)))
    for s in (5, 3, 2):
        Ds = blur(D, s); gy, gx = np.gradient(Ds); wide = max(np.hypot(*(np.array(ap(H, 1, .5)) - np.array(ap(H, 0, .5)))), 1); T = sample(blur(np.pad(art, 60), s * AW / wide), U * AW + 59.5, V * AH + 59.5)
        for _ in range(14):
            x, y = ap(H, U, V); cx, cy = ap(H, .5, .5); W = ((x > 1) & (x < w - 2) & (y > 1) & (y < h - 2)).astype(float); I = sample(Ds, x, y); r = (W * I * T).sum() / ((W * T * T).sum() + 1e-6) * T - I
            a = sample(gx, x, y); b = sample(gy, x, y); X = (x - cx) / 50; Y = (y - cy) / 50; J = np.stack([a, b, a * X + b * Y, b * X - a * Y, a * X - b * Y, a * Y + b * X], 1); A = J.T @ (J * W[:, None])
            q = np.linalg.solve(A + np.diag(np.diag(A).mean() * .02 * np.array([.05, .05, 1, 1, 3, 3])) + 1e-9 * np.eye(6), J.T @ (W * r))
            M = np.array([[1 + (q[2] + q[4]) / 50, (-q[3] + q[5]) / 50, 0], [(q[3] + q[5]) / 50, 1 + (q[2] - q[4]) / 50, 0], [0, 0, 1]]); H = shift(q[0], q[1]) @ shift(cx, cy) @ M @ shift(-cx, -cy) @ H
            if abs(q[:2]).max() < .03: break
    x, y = ap(H, U, V); return H / H[2, 2], float(np.corrcoef(sample(Ds, x, y), T)[0, 1])

def window(H, shape, pad=40):
    p = corners(H); x0, y0 = np.maximum(p.min(0) - pad, 0).astype(int); x1, y1 = np.minimum(p.max(0) + pad, (shape[1], shape[0])).astype(int); return x0, y0, x1, y1

def place(folder, art, off, s):
    """where the print sits in the ref frame, and its ink colour"""
    F = np.asarray(Image.open(f"{folder}/{s['ref']:04d}.png").convert('RGB'), dtype=np.float32); AH, AW = art.shape
    H = homog([((a - off[0]) / AW, (b - off[1]) / AH) for a, b, _, _ in s['points']], [p[2:] for p in s['points']]); x0, y0, x1, y1 = window(H, F.shape); f = F[y0:y1, x0:x1]
    D = old_ink(f); T = shift(-x0, -y0); K, match = fit(art, T @ H, D); K = np.linalg.inv(T) @ K; far = np.hypot(*(corners(K) - corners(H)).T).max(); ok = match > .4 and far < 15
    if ok: H = K / K[2, 2]
    ink = s.get('ink')
    if ink is None and ok:
        a = stamp(art, T @ H, f.shape[:2]); d = D * (blur(a, 1.5) > .05); m = d > np.percentile(d[a > .5], 80); clean = (D < .03).astype(np.float32)
        ink = np.median(f[m] / (blur(f * clean[..., None], 8) / (blur(clean, 8)[..., None] + 1e-3))[m], 0).tolist()
    if ink is None: ink = [.32, .32, .34]; print(f"  no usable old ink in frame {s['ref']}: used your points and a default ink colour")
    return H, np.array(ink), match, far

def render(job):
    src, dst, i, art, H, before, after, ink, reach = job; im = Image.open(f'{src}/{i:04d}.png').convert('RGB')
    if H is None: im.save(f'{dst}/{i:04d}.png', compress_level=1); return
    F = np.asarray(im, dtype=np.float32).copy(); x0, y0, x1, y1 = window(H, F.shape); f = F[y0:y1, x0:x1]; hw = f.shape[:2]; T = shift(-x0, -y0); D = old_ink(f)
    Y, X = np.mgrid[0:hw[0], 0:hw[1]]; u, v = ap(np.linalg.inv(T @ H), X, Y); zone = blur(((u > -.06) & (u < 1.06) & (v > -.035) & (v < 1.05)).astype(np.float32), 1.5)
    near = blur(grow(stamp(art, T @ H, hw) > .1, reach), 1.2); m = blur(grow(D > .045, 5), .8) * zone * near               # what to erase
    keep = (zone * (D < .045) * (m < .05)).astype(np.float32)[..., None]; n1, n2 = blur(keep, 4), blur(keep, 12); b1, b2 = blur(f * keep, 4) / (n1 + 1e-4), blur(f * keep, 12) / (n2 + 1e-4)
    w = np.clip(n1 / .15, 0, 1); card = b1 * w + b2 * (1 - w) + blur(np.random.default_rng(i).normal(0, 1, hw), .6)[..., None] * 2; m = (m * np.clip(n2[..., 0] / .03, 0, 1))[..., None]
    speed = max(np.hypot(*(np.array(ap(z, .5, .5)) - np.array(ap(H, .5, .5)))) for z in (before, after)); n = max(1, int(np.ceil(speed * .65)) | 1); a = 0
    for t in np.linspace(-.22, .22, n) if n > 1 else [0]: a = a + stamp(art, T @ homog(UNIT, (1 - abs(t)) * corners(H) + abs(t) * corners(before if t < 0 else after)), hw) / n   # motion blur
    F[y0:y1, x0:x1] = (f * (1 - m) + card * m) * (1 - blur(a, .45)[..., None] * (1 - ink)); Image.fromarray(F.round().clip(0, 255).astype('uint8')).save(f'{dst}/{i:04d}.png', compress_level=1)

def track_job(a): return track(*a)

def main():
    args = sys.argv[1:]; still = None
    if '--still' in args: k = args.index('--still'); still = int(args[k + 1]); del args[k:k + 2]
    if len(args) != 3: sys.exit(__doc__)
    src, spec, out = args; t0 = time.time()
    if os.path.abspath(src) == os.path.abspath(out): sys.exit('output must differ from input')
    S = json.load(open(spec)); here = os.path.dirname(os.path.abspath(__file__)); paths = [os.path.join(os.path.dirname(os.path.abspath(spec)), S['print']), brand.path(S['print']), brand.path(os.path.join('assets', S['print']))]
    path = next((p for p in paths if os.path.exists(p)), None) or sys.exit(f"artwork not found: {S['print']}"); art, ox, oy = load_art(path)
    with tempfile.TemporaryDirectory() as tmp:
        a, b = f'{tmp}/a', f'{tmp}/b'; os.mkdir(a); os.mkdir(b); subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', 'fps=24', f'{a}/%04d.png'], check=True); total = len(os.listdir(a)); jobs, owner, base = [], [], []
        for k, s in enumerate(S['shots']):
            lo, hi = s['frames']; hi = min(hi, total); H, ink, match, far = place(a, art, (ox, oy), s); base.append((H, ink)); print(f"shot {k + 1}: print matches the old ink {match:.2f}, moved {far:.1f} px from your points, ink {[round(float(z), 2) for z in ink]}")
            if still: parts = [[still]] if lo <= still <= hi else []
            elif s.get('locked'): parts = [list(range(i, min(i + 34, hi + 1))) for i in range(lo, hi + 1, 34)]
            else: parts = [p for p in (list(range(s['ref'], hi + 1)), list(range(lo, s['ref']))) if p]
            for p in parts: jobs.append((a, s['ref'], s['panel'], p)); owner.append(k)
        if not jobs: sys.exit('that frame is in none of the shots')
        with ProcessPoolExecutor(min(6, os.cpu_count() or 2)) as ex:
            got = [{} for _ in base]
            for k, r in zip(owner, ex.map(track_job, jobs)): got[k].update(r)
            where = {}
            for k, (s, (H, ink)) in enumerate(zip(S['shots'], base)):
                if not got[k]: continue
                weak = [f for f, (_, e) in sorted(got[k].items()) if e < .8]; print(f'shot {k + 1}: followed {len(got[k])} frames' + (f', LOOK AT THESE, weak match: {weak}' if weak else ', all solid'))
                rel = np.linalg.inv(homog(UNIT, s['panel'])) @ H; d = {f: h @ rel for f, (h, _) in got[k].items()}; d = d if still else smooth(d, 2 if s.get('locked') else .6)
                for f, h in d.items(): where[f] = (h, d.get(f - 1, h), d.get(f + 1, h), ink, s.get('reach', 13) | 1)
            list(ex.map(render, [(a, b, i, art, *where.get(i, (None,) * 5)) for i in ([still] if still else range(1, total + 1))], chunksize=1 if still else 8))
        if still:
            box = tuple(int(z) for z in window(where[still][0], Image.open(f'{a}/{still:04d}.png').size[::-1])); pics = [Image.open(f'{d}/{still:04d}.png').convert('RGB').crop(box) for d in (a, b)]; w, h = pics[0].size; z = Image.new('RGB', (w * 6 + 20, h * 3), 'white')
            for k, p in enumerate(pics): z.paste(p.resize((w * 3, h * 3), Image.LANCZOS), (k * (w * 3 + 20), 0))
            z.save(out)
        else:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', f'{b}/%04d.png', '-i', src, '-map', '0:v', '-map', '1:a?', '-c:a', 'copy', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], check=True)
    print(f'{out}  {time.time() - t0:.0f} s')

if __name__ == '__main__': main()
