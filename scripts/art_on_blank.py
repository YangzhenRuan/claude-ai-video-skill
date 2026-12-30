#!/usr/bin/env python3
"""Put real artwork (a printed sticker, a seal) over a blank oval or round label on a still.
Ask the image tool for a BLANK label, never for your logo; this finds the blank by its colour, fits an ellipse, and lays the art over it with the
label's own size and tilt, the light that falls on it, and a soft contact shadow. For a label that moves in a video use lid_print.py.
usage: art_on_blank.py <still> <art.png> <out.png> <x,y> [<x,y> ...] [--scale 1.06] [--tol 26] [--shadow .35] [--debug]
  x,y      any point on each blank label, in pixels of the still       --scale  art size against the blank (a bit over 1 hides its rim)
  --tol    how far a pixel may be from the blank's colour              --debug  draw the ellipses found instead of the art
The art is a PNG with transparency, cropped to its edge. In code: place(img, art, blank(img, (x, y)), scale).
Give two stills of one scene (lit and dark) the same geometry: call blank() on one, and pass gain for the other.
Needs opencv-python. Zoom in on every label afterwards."""
import argparse
import cv2, numpy as np

def blank(img, pt, tol=26, r=None):
    """((cx, cy), long axis, short axis, tilt in degrees, blank colour BGR)"""
    r = r or max(60, img.shape[1]//10); x, y = pt; x0, y0 = max(0, x-r), max(0, y-r); c = img[y0:y+r, x0:x+r].astype(np.int16)
    med = np.median(img[max(0, y-6):y+7, max(0, x-6):x+7].reshape(-1, 3), 0)
    m = (np.abs(c-med).max(2) < tol).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    lab = cv2.connectedComponents(m)[1]
    if not lab[y-y0, x-x0]: raise SystemExit(f'{pt} is not on an even patch of colour: move the point or raise tol')
    m = (lab == lab[y-y0, x-x0]).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    if m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any(): print(f'warning: the blank at {pt} runs to the edge of the search box; lower tol or check with --debug')
    k = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
    (cx, cy), (a, b), ang = cv2.fitEllipse(cv2.convexHull(k))
    if a < b: a, b, ang = b, a, ang-90
    return (cx+x0, cy+y0), a, b, (ang+90) % 180-90, med

def paper(art):
    """The art's own base colour: the most common colour of its solid pixels."""
    p = art[art[..., 3] > 250][:, :3]; q = (p//8).astype(np.int32); key = q[:, 0]*1024+q[:, 1]*32+q[:, 2]
    return np.median(p[key == np.bincount(key).argmax()], 0)

def place(img, art, geo, scale=1.06, gain=None, shadow=.35):
    """gain: BGR multiplier for the art, the light on the label. Default: blank colour / the art's base colour."""
    (cx, cy), a, b, ang, med = geo; h, w = art.shape[:2]; W = max(a, b*w/h)*scale; s = W/w; SS = 4
    if w/h < 1.1: ang = 0                                    # a round label has no tilt to read
    x0, y0, bw, bh = int(cx-W*.75), int(cy-W*.75), int(W*1.5), int(W*1.5)
    M = cv2.getRotationMatrix2D((w/2, h/2), -ang, s*SS); M[:, 2] += [(cx-x0)*SS-w/2, (cy-y0)*SS-h/2]
    pm = art.astype(np.float32)/255; pm[..., :3] *= pm[..., 3:]
    o = cv2.warpAffine(pm, M, (bw*SS, bh*SS), flags=cv2.INTER_AREA if s*SS < 1 else cv2.INTER_CUBIC); o = cv2.resize(o, (bw, bh), interpolation=cv2.INTER_AREA)
    if gain is None: gain = np.clip(med/np.maximum(paper(art), 1), 0, 1.6)
    H, V = img.shape[:2]; u0, v0, u1, v1 = max(0, x0), max(0, y0), min(V, x0+bw), min(H, y0+bh); o = o[v0-y0:v1-y0, u0-x0:u1-x0]     # labels near the frame edge
    out = img.astype(np.float32); t = out[v0:v1, u0:u1]; al = o[..., 3:]
    sh = cv2.GaussianBlur(np.roll(al[..., 0], (2, 2), (0, 1)), (0, 0), 2.5)[..., None]*shadow
    t[:] = t*(1-sh*(1-al))*(1-al)+o[..., :3]*255*gain
    return np.clip(out, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('still'); p.add_argument('art'); p.add_argument('out'); p.add_argument('points', nargs='+')
    p.add_argument('--scale', type=float, default=1.06); p.add_argument('--tol', type=int, default=26); p.add_argument('--shadow', type=float, default=.35); p.add_argument('--debug', action='store_true')
    a = p.parse_args(); img = cv2.imread(a.still); art = cv2.imread(a.art, -1)
    if img is None or art is None or art.ndim < 3 or art.shape[2] < 4: raise SystemExit('need a readable still and an art PNG with transparency')
    geos = [blank(img, tuple(int(float(v)) for v in q.split(',')), a.tol) for q in a.points]
    for g in geos:
        print('blank at (%.0f, %.0f), %.0f x %.0f px, tilt %.1f' % (*g[0], g[1], g[2], g[3]))
        if a.debug: cv2.ellipse(img, (g[0], (g[1], g[2]), g[3]), (0, 0, 255), 2)
        else: img = place(img, art, g, a.scale, shadow=a.shadow)
    cv2.imwrite(a.out, img)
