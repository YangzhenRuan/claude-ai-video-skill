#!/usr/bin/env python3
"""Word-swap format: a big fixed word whose round letter is the product in the hand.
Moves and scales each shot so its product sits exactly on the missing letter, then draws the word
over the hand but under the product, and the name near the top. The word never moves between shots.
usage: word_swap.py <in.mp4> <spec.json> <out.mp4> [--still <seconds> <out.png>]
spec.json (all pixels are in the source video):
{"word":"Soft","letter":1,"size":330,"y":600,"gap":0.92,
 "shots":[{"start":0,"end":2.4,"name":"Opal","sub":"THE ORANGE","cx":274,"cy":602,"rx":108,"ry":108,
           "keys":[[1.2,274,606,120,96]]}]}
size = font size, y = middle of the round letter, gap = share of the product width kept free of letters.
cx..ry = product ellipse at the start of the shot; keys = [seconds into shot, cx, cy, rx, ry] if it moves. While it is squeezed,
road showing inside the ellipse is left out by colour (sat, light), so the letters stay whole; "cut": false turns that off.
Names are in the brand fonts; "name_font": "didot" uses macOS Didot instead. "word_font": "site" sets the big word in the brand serif (default: rounded).
A shot filmed too close shows its edges when scaled down: give it "grow": 1.1 to keep its product a little bigger than the letter."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from itertools import islice
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
import sitefont
if len(sys.argv) not in (4, 7): sys.exit(__doc__)
src, spec, out = sys.argv[1:4]
if os.path.abspath(src) == os.path.abspath(out): sys.exit('output must differ from input')
S = json.load(open(spec, encoding='utf8'))
def probe(e, *a):
    return subprocess.check_output(['ffprobe', '-v', 'error', *a, '-show_entries', e, '-of', 'csv=p=0:s=x', src], text=True).strip().rstrip('x')
W, H, rate = probe('stream=width,height,r_frame_rate', '-select_streams', 'v:0').split('x')[:3]
W, H = int(W), int(H); n, d = map(int, rate.split('/')); fps = n/d
has_audio = bool(probe('stream=index', '-select_streams', 'a'))
FD = '/System/Library/Fonts/'
big = ImageFont.truetype(FD+'Supplemental/Arial Rounded Bold.ttf', S['size'])
def pick(path, size, style):
    for i in range(12):
        try: f = ImageFont.truetype(path, size, index=i)
        except OSError: break
        if f.getname()[1] == style: return f
    sys.exit(f'{style} not found in {path}')
k = W/720
name_f, sub_f = pick(FD+'Supplemental/Didot.ttc', round(64*k), 'Bold'), pick(FD+'Menlo.ttc', round(21*k), 'Bold')
word, li = S['word'], S['letter']; pre, post = word[:li], word[li+1:]
def tint(m, px, src_px):                                           # white text on nothing, from a brand-font mask
    m = m.resize((max(1, round(m.width*px/src_px)), round(m.height*px/src_px)), Image.LANCZOS)
    i = Image.new('RGBA', m.size, (255, 255, 255, 0)); i.putalpha(m); return i
SITE_W, SITE_N = S.get('word_font', 'round') == 'site', S.get('name_font', 'site') == 'site'
diam = S.get('diameter', round(big.getlength('o')*1.12))          # on-screen product width
g = diam*S.get('gap', .92); wp, ws = big.getlength(pre), big.getlength(post)
if SITE_W:
    ms, b0, x0h = sitefont.on_baseline([pre, post], 'serif', 240); q = S['size']/240
    ip, is_ = (tint(m, S['size'], 240) for m in ms); wp, ws = ip.width, is_.width
x0 = (W-(wp+g+ws))/2; ox, oy = x0+wp+g/2, S['y']                    # centre of the missing letter
xh = x0h*q if SITE_W else -big.getbbox('x', anchor='ls')[1]; base = oy+xh/2
def layer(name, sub):
    t = Image.new('RGBA', (W, H), (255, 255, 255, 0)); d = ImageDraw.Draw(t)
    if SITE_W:
        for im, x in ((ip, x0), (is_, x0+wp+g)): t.alpha_composite(im, (round(x), round(base-b0*q)))
    else:
        d.text((x0, base), pre, font=big, fill='white', anchor='ls')
        d.text((x0+wp+g, base), post, font=big, fill='white', anchor='ls')
    n = Image.new('RGBA', (W, H), (255, 255, 255, 0)); d2 = ImageDraw.Draw(n); y = S.get('name_y', round(H*.2))
    if SITE_N:
        for (ms, b), text, px, yy in ((names, name, 70*k, y), (subs, sub, 23*k, y+38*k)):
            if text: im = tint(ms[text], px, 200); n.alpha_composite(im, (round((W-im.width)/2), round(yy-b*px/200)))
    else:
        d2.text((W/2, y), name, font=name_f, fill='white', anchor='ms')
        if sub: d2.text((W/2, y+36*k), f'[{sub}]', font=sub_f, fill='white', anchor='ms')
    def shadow(a, b, o):
        s = Image.new('RGBA', (W, H), (0, 0, 0, 0)); s.putalpha(a.getchannel('A').filter(ImageFilter.GaussianBlur(b)).point(lambda v: int(v*o))); return s
    return Image.alpha_composite(shadow(t, 7*k, .28), t), Image.alpha_composite(shadow(n, 5*k, .35), n)
shots = S['shots']
if SITE_N:
    def site(texts, style): ms, b, _ = sitefont.on_baseline(texts, style, 200); return dict(zip(texts, ms)), b
    names, subs = site([s['name'] for s in shots], 'serif'), site([s['sub'] for s in shots if s.get('sub')] or ['x'], 'sans')
layers = [layer(s['name'], s.get('sub', '')) for s in shots]
def ell(s, t):
    ks = [[0, s['cx'], s['cy'], s['rx'], s['ry']]]+s.get('keys', [])
    return [float(np.interp(t, [q[0] for q in ks], [q[i] for q in ks])) for i in range(1, 5)]
def frame(im, t):
    i = next((j for j, s in enumerate(shots) if s['start'] <= t < s['end']), None)
    if i is None: return None
    s = shots[i]; z = diam*s.get('grow', 1)/(2*s['rx'])                             # constant per shot: only the hand moves
    a = im.transform((W, H), Image.AFFINE, (1/z, 0, s['cx']-ox/z, 0, 1/z, s['cy']-oy/z), Image.BICUBIC).convert('RGBA')
    cx, cy, rx, ry = ell(s, t-s['start']); cx, cy = (cx-s['cx'])*z+ox, (cy-s['cy'])*z+oy; rx *= z; ry *= z
    m = Image.new('L', (W*2, H*2), 0); ImageDraw.Draw(m).ellipse([2*(cx-rx), 2*(cy-ry), 2*(cx+rx), 2*(cy+ry)], fill=255)
    m = m.resize((W, H), Image.LANCZOS)
    if S.get('cut', True):                                         # inside the circle, bare road does not hide the letters
        px = np.asarray(a.convert('RGB')).astype(np.int16); hi, lo = px.max(2), px.min(2)
        solid = Image.fromarray((((hi-lo) > S.get('sat', 38)) | (lo > S.get('light', 150))).astype(np.uint8)*255)
        solid = solid.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
        m = ImageChops.darker(m, solid)
    m = m.filter(ImageFilter.GaussianBlur(1.1*k))
    r = Image.alpha_composite(a, layers[i][0]); r.paste(a, (0, 0), m)
    return Image.alpha_composite(r, layers[i][1]).convert('RGB')
def check():                                                       # a shifted shot must still fill the frame
    for s in shots:
        z = diam*s.get('grow', 1)/(2*s['rx']); l, t = s['cx']-ox/z, s['cy']-oy/z; r, b = l+W/z, t+H/z
        if l < -1 or t < -1 or r > W+1 or b > H+1: sys.exit(f"{s['name']}: edges show, frame would need {l:.0f},{t:.0f} to {r:.0f},{b:.0f} of {W}x{H}")
check()
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
still = float(sys.argv[5]) if len(sys.argv) == 7 else None; enc = None
if still is None:
    a = ['-i', src, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-shortest'] if has_audio else ['-map', '0:v']
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', rate, '-i', '-', *a,
                            '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
def read():
    f = 0
    while len(raw := dec.stdout.read(W*H*3)) == W*H*3:
        yield Image.frombuffer('RGB', (W, H), raw), f/fps; f += 1
if still is not None:
    r = next((frame(im, t) for im, t in read() if t >= still), None); dec.kill()
    (r or sys.exit('no shot at that time')).save(sys.argv[6]); sys.exit()
src_frames = read()
with ThreadPoolExecutor(6) as ex:                                  # 24 frames at a time keeps memory small
    while b := list(islice(src_frames, 24)):
        for r in ex.map(lambda q: frame(*q), b):
            if r is not None: enc.stdin.write(r.tobytes())
enc.stdin.close(); sys.exit(enc.wait())
