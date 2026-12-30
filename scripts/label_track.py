"""Put the real artwork over an AI-drawn oval or round label (sticker, badge) that moves with the thing it sits on: a bag in a hand, a cup, a jar.
label_track.py <frames dir> <ref frame n> <x,y> --art label.png [options]
<frames dir>: images of one shot (file order, or the order in index.json {"files": [...]}); frames are overwritten, originals are kept in <frames dir>/raw.
<ref frame n> <x,y>: a sharp frame (0-based) and the label's centre in it. From there it follows the label both ways and paints the artwork with the same size, tilt, light and motion blur.
--art PNG with transparency, cropped to the label · --size guess of its long side in the ref frame, px
--also 38:700,600   more ref frames, when the label leaves the picture in between; short gaps are interpolated
--self 103,69,2     the AI label is too faint or too wrong for the artwork to match: follow its own outline, given as long side, short side, tilt in the ref frame
--shutter .3        motion blur, as a share of the move per frame · --min match needed to accept a frame · --scale artwork a little larger than the AI label
--add               second and later labels in the same frames · --track only track (several can run at once), paint later · --fresh track again · --debug draw the outline
--gain 1            light on the label; measured by itself for a dark label with pale lettering, set it for other labels
Look at every frame of a fast move afterwards. Needs opencv."""
import os, json, argparse, shutil, numpy as np, cv2
p = argparse.ArgumentParser(); p.add_argument('dir'); p.add_argument('ref', type=int); p.add_argument('pt'); p.add_argument('--min', type=float, default=.45); p.add_argument('--scale', type=float, default=1.05); p.add_argument('--debug', action='store_true'); p.add_argument('--add', action='store_true'); p.add_argument('--fresh', action='store_true'); p.add_argument('--track', action='store_true'); p.add_argument('--self', default=''); p.add_argument('--shutter', type=float, default=.45); p.add_argument('--also', nargs='*', default=[]); p.add_argument('--art', required=True); p.add_argument('--size', type=float, default=110); p.add_argument('--gain', type=float, default=0)
A = p.parse_args(); D = A.dir.rstrip('/'); R = D + '/raw'; os.makedirs(R, exist_ok=True)
F = json.load(open(D + '/index.json'))['files'] if os.path.exists(D + '/index.json') else sorted(f for f in os.listdir(D) if f.lower().endswith(('.jpg', '.jpeg', '.png')))
art = cv2.imread(A.art, -1).astype(np.float32) / 255; ah, aw = art.shape[:2]
for f in F:
    if not os.path.exists(f'{R}/{f}'): shutil.copy2(f'{D}/{f}', f'{R}/{f}')
cv2.setNumThreads(2); ims = [cv2.imread(f"{R}/{f}") for f in F]      # always track on the untouched frames
GA = cv2.cvtColor((art[..., :3] * art[..., 3:] * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
TM, MG = art[..., 3], 1.0
if A.self:                                                           # the AI label is too faint for the artwork: follow its own outline, given by hand in the ref frame as a,b,t
    a_, b_, t_ = map(float, A.self.split(',')); x_, y_ = map(int, A.pt.split(',')); MG = 1.3; r_ = np.radians(t_); C, S = np.cos(r_), np.sin(r_)
    N = np.array([[C * a_ * MG / aw, -S * b_ * MG / ah, 0], [S * a_ * MG / aw, C * b_ * MG / ah, 0]]); N[:, 2] = np.array([x_, y_]) - N[:, :2] @ [aw / 2, ah / 2]
    GA = cv2.warpAffine(cv2.cvtColor(ims[A.ref], cv2.COLOR_BGR2GRAY).astype(np.float32), N.astype(np.float32), (aw, ah), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    TM = np.zeros((ah, aw), np.float32); cv2.ellipse(TM, (aw // 2, ah // 2), (aw // 2, ah // 2), 0, 0, 360, 1, -1)
def tpl(a, asp, t):                                                  # the real sticker, grey, at long axis a, short axis asp*a, tilt t
    a = a * MG; b = a * asp; r = np.radians(t); C, S = np.cos(r), np.sin(r); w, h = int(a * abs(C) + b * abs(S)) + 3, int(a * abs(S) + b * abs(C)) + 3
    M = np.array([[C * a / aw, -S * b / ah, 0], [S * a / aw, C * b / ah, 0]]); M[:, 2] = np.array([w / 2, h / 2]) - M[:, :2] @ [aw / 2, ah / 2]; sg = max(.5, .45 * aw / a)
    o = cv2.warpAffine(cv2.GaussianBlur(GA, (0, 0), sg), M.astype(np.float32), (w, h)); m = cv2.warpAffine(TM, M.astype(np.float32), (w, h)); return cv2.GaussianBlur(o, (0, 0), .8), (m > .5).astype(np.float32)
def score(g, c, r, a, asp, t):
    T, m = tpl(a, asp, t); h, w = T.shape; x0, y0 = int(max(0, c[0] - r - w / 2)), int(max(0, c[1] - r - h / 2)); q = g[y0:int(c[1] + r + h / 2), x0:int(c[0] + r + w / 2)]
    if q.shape[0] < h or q.shape[1] < w: return -1, None
    n = m.sum(); z = (T - (T * m).sum() / n) * m; K = np.sqrt((z * z).sum()); P = lambda I, k: cv2.matchTemplate(I, k, cv2.TM_CCORR)
    e = P(q, m); var = np.maximum(P(q * q, m) - e * e / n, 1e-3); R_ = P(q, z) / (K * np.sqrt(var)); _, v, _, l = cv2.minMaxLoc(R_)
    sub = [0, 0]
    for k, (dx, dy) in enumerate(((1, 0), (0, 1))):
        X, Y = l
        if dx <= X < R_.shape[1] - dx and dy <= Y < R_.shape[0] - dy: A_, B_, C_ = R_[Y - dy, X - dx], R_[Y, X], R_[Y + dy, X + dx]; sub[k] = .5 * (A_ - C_) / (A_ - 2 * B_ + C_ - 1e-9)
    return v, [x0 + l[0] + sub[0] + w / 2 - .5, y0 + l[1] + sub[1] + h / 2 - .5]
PAD = 60                                                             # a label may run off the picture
def find(im, c, size, first=False, asp0=ah / aw, t0=0, calm=False):
    g = cv2.GaussianBlur(cv2.cvtColor(cv2.copyMakeBorder(im, PAD, PAD, PAD, PAD, cv2.BORDER_REPLICATE), cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), .7); c = np.array(c) + PAD; best = (-1, None)
    def go(r, sizes, asps, ts):
        nonlocal best
        for a in sizes:
            for q in asps:
                for t in ts:
                    v, l = score(g, best[1][:2] if best[1] and r < 9 else c, r, a, q, t)
                    if v > best[0]: best = (v, [*l, a, a * q, t])
    if first: go(26, size * np.geomspace(.55, 1.6, 15), [asp0], np.arange(-25, 26, 6))
    elif calm: best = (0, [c[0], c[1], size, size * asp0, t0])               # hardly moving: only the fine search
    else: go(30, size * np.linspace(.84, 1.16, 7), [asp0], t0 + np.array([-7, 0, 7]))
    if best[1] is None: return best
    a, t = best[1][2], best[1][4]; go(5, a * np.linspace(.94, 1.06, 5), asp0 * np.linspace(.92, 1.08, 5), t + np.array([-3, 0, 3]))
    a, b, t = best[1][2:]; go(3, a * np.array([.985, 1, 1.015]), b / a * np.array([.98, 1, 1.02]), t + np.array([-1.2, 0, 1.2])); 
    if calm and best[0] <= .7: return find(im, c - PAD, size, False, asp0, t0)
    return best[0], [best[1][0] - PAD, best[1][1] - PAD, *best[1][2:]]
C_ = f'{D}/track-{A.ref}-{A.pt}.json'
if os.path.exists(C_) and not A.fresh: G, V = [{int(k): v for k, v in d.items()} for d in json.load(open(C_))]
else:
    G, V = {}, {}
    for REF, PT in [(A.ref, A.pt)] + [(int(q.split(':')[0]), q.split(':')[1]) for q in A.also]:
        x, y = map(int, PT.split(',')); v, g = find(ims[REF], (x, y), A.size, True) if not A.self or REF != A.ref else (1., [x, y, a_, b_, t_]); print('ref match %.2f' % v, [round(float(q), 1) for q in g]); g1, v1 = {REF: g}, {REF: v}
        if v < .5: raise SystemExit('no sticker found in the ref frame')
        for step in (1, -1):
            last, vel, miss = np.array(g1[REF]), np.zeros(2), 0; i = REF + step
            while 0 <= i < len(F) and miss < 3:
                v, g = find(ims[i], last[:2] + vel * (miss + 1), last[2], asp0=last[3] / last[2], t0=last[4], calm=v1.get(i - step, 0) > .75 and np.hypot(*vel) < 5)
                if v > A.min: vel = (np.array(g)[:2] - last[:2]) / (miss + 1); last = np.array(g); g1[i] = g; v1[i] = v; miss = 0
                else: miss += 1
                i += step
        for k in g1:
            if v1[k] > V.get(k, 0): G[k], V[k] = g1[k], v1[k]
    json.dump([{k: [float(q) for q in g] for k, g in G.items()}, {k: float(v) for k, v in V.items()}], open(C_, 'w'))
if A.track: raise SystemExit(print('tracked', len(G)))
ks = sorted(G); print(f'found in {len(ks)} of {len(F)} frames, {ks[0]}..{ks[-1]}, gaps', [k for k in range(ks[0], ks[-1]) if k not in G]); print('match', ' '.join(f'{k}:{V[k]:.2f}' for k in ks[:14]), '...', min(V.values()))
raw = np.array([[np.interp(k, ks, [G[j][c] for j in ks]) for c in range(5)] for k in range(ks[0], ks[-1] + 1)]); n = len(raw); sm = raw.copy()
for i in range(n):                                                   # quadratic fit over 5 frames: no jitter, follows the move
    a, b = max(0, i - 2), min(n, i + 3); t = np.arange(a, b) - i
    if b - a >= 4:
        for c in range(5): sm[i, c] = np.polyfit(t, raw[a:b, c], 2 if c < 2 else 1)[-1]
paper = art[art[..., 3] > .98][:, :3]; key = (paper * 31).astype(int); key = key[:, 0] * 1024 + key[:, 1] * 32 + key[:, 2]; paper = np.median(paper[key == np.bincount(key).argmax()], 0) * 255; SS = 3
def light(f, g):                                                     # the light on the label: the dark part of the AI label against the artwork's main colour
    e = np.zeros(ims[f].shape[:2], np.uint8); cv2.ellipse(e, ((g[0], g[1]), (g[2] * .8, g[3] * .8), g[4]), 1, -1); px = ims[f][e > 0].astype(np.float32); lo = px[px.mean(1) <= np.percentile(px.mean(1), 55)]; return np.median(lo, 0) / np.maximum(paper, 1)
GAIN = A.gain * np.ones(3) if A.gain else np.clip(np.median([light(k, G[k]).mean() for k in ks if V[k] >= min(.75, np.median(list(V.values())))]), .5, 1.45) * np.ones(3); print('light', GAIN.round(2))
for i in range(n):
    f = ks[0] + i; im = (cv2.imread(f'{D}/{F[f]}') if A.add else ims[f]).astype(np.float32); H, W = im.shape[:2]; cx, cy, a, b, t = sm[i]; v = (sm[min(i + 1, n - 1)] - sm[max(i - 1, 0)])[:2] / max(1, min(i + 1, n - 1) - max(i - 1, 0))
    if A.debug: cv2.ellipse(im, ((cx, cy), (a, b), t), (0, 0, 255), 1); cv2.imwrite(f'{D}/{F[f]}', im); continue
    bw = int(a * 1.7); x0, y0 = int(cx - bw / 2), int(cy - bw / 2); sx, sy = a * A.scale / aw, b * A.scale / ah; r = np.radians(t); C, S = np.cos(r), np.sin(r)
    M = np.array([[C * sx, -S * sy, 0], [S * sx, C * sy, 0]]) * SS; M[:, 2] = np.array([cx - x0, cy - y0]) * SS - M[:, :2] @ [aw / 2, ah / 2]
    pm = art.copy(); pm[..., :3] *= pm[..., 3:]; pm = cv2.GaussianBlur(pm, (0, 0), max(.3, .3 / (sx * SS)))
    o = cv2.resize(cv2.warpAffine(pm, M.astype(np.float32), (bw * SS, bw * SS), flags=cv2.INTER_LINEAR), (bw, bw), interpolation=cv2.INTER_AREA)
    L = np.hypot(*v) * A.shutter                                          # shutter: a bit under half a frame
    if L > 1.5: N = int(L) + 1; o = np.mean([cv2.warpAffine(o, np.float32([[1, 0, v[0] * A.shutter * u], [0, 1, v[1] * A.shutter * u]]), (bw, bw)) for u in np.linspace(-.5, .5, N + 1)], 0)
    o = cv2.GaussianBlur(o, (0, 0), .55)
    u0, v0, u1, v1 = max(0, x0), max(0, y0), min(W, x0 + bw), min(H, y0 + bw); o = o[v0 - y0:v1 - y0, u0 - x0:u1 - x0]; T = im[v0:v1, u0:u1]; T[:] = T * (1 - o[..., 3:]) + np.clip(o[..., :3] * 255 * GAIN, 0, 255)
    cv2.imwrite(f'{D}/{F[f]}', np.clip(im, 0, 255).astype(np.uint8), [1, 97] if F[f].lower().endswith(('.jpg', '.jpeg')) else [])
