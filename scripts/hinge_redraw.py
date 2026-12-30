#!/usr/bin/env python3
"""Redraw a lid (box, door, laptop screen) closing on its hinge, over the frames where the AI slid it down like a blind or bent the box.
Costs no credits. Needs a locked shot, one clean frame with the lid open and one clean frame with it shut.
usage: hinge_redraw.py <in.mp4> <spec.json> <out folder> [--strip strip.jpg]    writes <frame>.png for every redrawn frame
spec.json, frames counted at 24 fps from 1, points in pixels of the clip:
{"open": 125, "shut": 134,                           last clean open frame, first clean shut frame
 "contact": 131,                                     frame where the lid lands: put it on the slam in the sound
 "inside":  [[0,30],[720,30],[640,440],[80,440]],    inside face in the open frame: free edge left, right, hinge right, hinge left
 "outside": [[90,422],[622,422],[636,953],[75,953]], outer face in the shut frame: hinge left, right, free edge right, left (keep off fingers)
 "front":   [[75,957],[636,957],[655,1052],[53,1052]],  optional front panel hanging from the free edge in the shut frame
 "box": [62,436,658,1066],                           x0,y0,x1,y1 the lid comes down over: kept from the open frame until covered
 "open_angle": 118,                                  lid angle in the open frame, degrees from shut (leaning back past upright: >90)
 "camera": 2000,                                     camera height in px: lower = more perspective on the swinging edge
 "front_depth": 130,                                 how far the front panel reaches ahead while it swings, px
 "bounce": [7, -3, 1]}                               px the shut frame jumps on contact and after; held until "shut"
The lid falls with an ease-in: the inside face narrows to the hinge, then the outer face swings over, 21 sub-frames of motion blur
each. Rows above the hinge come from the shut frame; everything outside "box" fades from the open frame to the shut frame.
Check the strip, then put the frames into the build in place of the AI's."""
import sys, os, json, math
import cv2, numpy as np

a = [x for x in sys.argv[1:] if not x.startswith('--')]
src, spec, outdir = a[0], json.load(open(a[1])), a[2]
strip = sys.argv[sys.argv.index('--strip') + 1] if '--strip' in sys.argv else None
os.makedirs(outdir, exist_ok=True)
OPEN, SHUT, CONTACT = spec['open'], spec['shut'], spec['contact']
cap = cv2.VideoCapture(src); fr = {}; i = 0
while i < SHUT:
    ok, f = cap.read()
    if not ok: break
    i += 1
    if i in (OPEN, SHUT): fr[i] = f.astype(np.float32)
A, B = fr[OPEN], fr[SHUT]
Hh, Ww = A.shape[:2]

IN = np.float32(spec['inside']); OUT = np.float32(spec['outside']); FRONT = np.float32(spec['front']) if spec.get('front') else None
PHI0, D, FDEPTH = float(spec.get('open_angle', 118)), float(spec.get('camera', 2000)), float(spec.get('front_depth', 130))
CY = Hh / 2
HO = ((IN[2][1] + IN[3][1]) / 2, IN[3][0], IN[2][0])          # hinge in the open frame: y, left x, right x
HS = ((OUT[0][1] + OUT[1][1]) / 2, OUT[0][0], OUT[1][0])      # hinge in the shut frame
L = (OUT[2][1] + OUT[3][1]) / 2 - HS[0]                       # lid depth
CX, HW = (OUT[2][0] + OUT[3][0]) / 2, (OUT[2][0] - OUT[3][0]) / 2
IN_Y, IN_CX, IN_HW = (IN[0][1] + IN[1][1]) / 2, (IN[0][0] + IN[1][0]) / 2, (IN[1][0] - IN[0][0]) / 2
x0, y0, x1, y1 = spec['box']

def hinge(phi):
    t = phi / PHI0; return [s + (o - s) * t for s, o in zip(HS, HO)]

def proj(phi, H):
    r = math.radians(phi); m = D / (D - L * math.sin(r))
    return CY + (H + L * math.cos(r) - CY) * m, m

PHIE = next(p / 10 for p in range(0, int(PHI0 * 10)) if proj(p / 10, hinge(p / 10)[0])[0] < hinge(p / 10)[0])   # edge-on
YF0, M0 = proj(PHI0, hinge(PHI0)[0])

def warp(img, s, d):
    d = np.float32(d); w = cv2.warpPerspective(img, cv2.getPerspectiveTransform(s, d), (Ww, Hh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = np.zeros((Hh * 4, Ww * 4), np.uint8); cv2.fillConvexPoly(m, np.int32(np.round(d * 4)), 255)   # the quad only, 4x for a clean edge
    return w, (cv2.resize(m, (Ww, Hh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255)[..., None]

def soft_rect(a, b, c, d, s=6):
    m = np.zeros((Hh, Ww), np.float32); m[int(b):int(d), int(a):int(c)] = 1; return cv2.GaussianBlur(m, (0, 0), s)[..., None]

BOX, TOP = soft_rect(x0, y0, x1, y1), soft_rect(0, 0, Ww, HO[0] - 8, 5)
YY = np.arange(Hh, dtype=np.float32)[:, None, None]
def plate(w): return (A * BOX + (A * (1 - w) + B * w) * (1 - BOX)) * (1 - TOP) + B * TOP

def lid(base, phi):
    H, xl, xr = hinge(phi); yf, m = proj(phi, H)
    if phi > PHIE:   # inside face, narrowing toward the hinge
        k = (phi - PHIE) / (PHI0 - PHIE); y = yf + (IN_Y - YF0) * k; hw = IN_HW * m / M0; cx = CX + (IN_CX - CX) * k
        w, al = warp(A, IN, [[cx - hw, y], [cx + hw, y], [xr, H], [xl, H]])
        return base * (1 - al) + w * (1 - 0.18 * (1 - k)) * al
    r = math.radians(phi); fl, frr = [CX - HW * m, yf], [CX + HW * m, yf]; shade = 0.82 + 0.18 * math.cos(r); out = base
    fh = 0
    if FRONT is not None:
        h0 = (FRONT[2][1] + FRONT[3][1] - FRONT[0][1] - FRONT[1][1]) / 2
        fh = FDEPTH * math.sin(r) * m + h0 * math.cos(r)
    sh = 1 - 0.38 * math.sin(r) * np.exp(-np.clip(YY - (yf + fh), 0, None) / 70.0) * (YY > yf)   # the lid's shadow ahead of it
    out = out * (1 - BOX * (1 - sh))
    if FRONT is not None:
        w, al = warp(B, FRONT, [fl, frr, [frr[0] + (FRONT[2][0] - FRONT[1][0]) * m, yf + fh], [fl[0] + (FRONT[3][0] - FRONT[0][0]) * m, yf + fh]])
        out = out * (1 - al) + w * shade * 0.9 * al
    w, al = warp(B, OUT, [[xl, H], [xr, H], frr, fl])
    return out * (1 - al) + w * shade * al

n = CONTACT - OPEN
def phi_at(f): t = min(max((f - OPEN) / n, 0), 1); return PHI0 * (1 - t * t)
done = {}
for f in range(OPEN + 1, CONTACT):
    w = 0.8 * ((f - OPEN - 1) / max(n - 2, 1)) ** 1.3
    subs = np.linspace(f - 0.5, f + 0.5, 21); acc = 0
    for s in subs: acc = acc + lid(plate(w), phi_at(s))
    done[f] = np.clip(acc / len(subs), 0, 255).astype(np.uint8)
bounce = spec.get('bounce', [7, -3, 1])
for j, f in enumerate(range(CONTACT, SHUT)):
    dy = bounce[j] if j < len(bounce) else 0
    g = cv2.warpAffine(B, np.float32([[1, 0, 0], [0, 1, dy]]), (Ww, Hh), borderMode=cv2.BORDER_REPLICATE)
    if j < 2: g = cv2.GaussianBlur(g, (1, 0), sigmaX=0.1, sigmaY=(3, 1.5)[j])
    done[f] = np.clip(g, 0, 255).astype(np.uint8)
for f, g in done.items(): cv2.imwrite(os.path.join(outdir, f'{f}.png'), g)
print(f'edge-on at {PHIE:.1f} deg; wrote {min(done)}-{max(done)}')
if strip:
    row = [A.astype(np.uint8)] + [done[f] for f in sorted(done)] + [B.astype(np.uint8)]
    th = [cv2.resize(x, (Ww // 4, Hh // 4), interpolation=cv2.INTER_AREA) for x in row]
    for k, t in zip([OPEN] + sorted(done) + [SHUT], th): cv2.putText(t, str(k), (5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    cv2.imwrite(strip, np.hstack(th))
