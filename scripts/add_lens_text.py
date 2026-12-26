#!/usr/bin/env python3
"""The "speck on the lens": white text that starts as a tiny smudge and grows as the person pinches.
usage: add_lens_text.py <in.mp4> <lens.json> <out.mp4>     (still image: <in.jpg> <lens.json> <out.jpg> <time s>)
lens.json: {"lines":[["Landing in",1],["Feb 1",1.6],["Shipping from the US & Canada",0.42,"sans"]], "x":360, "y":600,
            "keys":[[0,30],[4.0,30],[4.4,120],[5.0,120],[5.4,380]], "fade":[8.0,8.5]}
lines = [text, size relative to the first line, "serif" (default) or "sans"], in the brand fonts; x,y = centre and keys = [time, text width], in pixels of a 720-wide video.
Between two keys the width eases; repeat a width to hold it. A key may also be [time, width, x, y] to drift while growing."""
import json, os, subprocess, sys
from PIL import Image, ImageFilter
import sitefont
if len(sys.argv) not in (4, 5): sys.exit(__doc__)
src, spec, out = sys.argv[1:4]; S = json.load(open(spec, encoding='utf8'))
if os.path.abspath(src) == os.path.abspath(out): sys.exit('output must differ from input')
def block():
    m = sitefont.mask(S['lines'], gap=S.get('gap', .02)); pad = 60
    im = Image.new('L', (m.width+2*pad, m.height+2*pad), 0); im.paste(m, (pad, pad)); return im, m.width
MASK, TW = block()
def at(t):                                           # width, x, y at time t
    k = [(q+[S['x'], S['y']])[:4] if len(q) == 2 else q for q in S['keys']]
    if t <= k[0][0]: return k[0][1:]
    for p, q in zip(k, k[1:]):
        if t <= q[0]:
            u = (t-p[0])/(q[0]-p[0]) if q[0] > p[0] else 1; u = u*u*(3-2*u)
            return [i+(j-i)*u for i, j in zip(p[1:], q[1:])]
    return k[-1][1:]
def draw(im, t):
    k = im.width/720; f0, f1 = S.get('fade', [1e9, 1e9+1]); al = min(1, max(0, 1-(t-f0)/(f1-f0)))
    if al <= 0: return im
    w, cx, cy = at(t); s = w*k/TW; m = MASK.resize((max(1, round(MASK.width*s)), max(1, round(MASK.height*s))), Image.LANCZOS)
    small = max(0, 1-(w-30)/90)                      # tiny = soft grey-white smudge, big = crisp text
    if small > 0: m = m.filter(ImageFilter.GaussianBlur(2.9*k*small**2)).point(lambda v: min(235, int(v*(1+1.5*small))))
    x, y = round(cx*k-m.width/2), round(cy*k-m.height/2)
    sh = m.filter(ImageFilter.GaussianBlur(max(.5, w*k/70))).point(lambda v: int(v*.45*al))
    im.paste((20, 14, 10), (x, y+max(1, round(w*k/250))), sh); im.paste((255, 255, 255), (x, y), m.point(lambda v: int(v*al)))
    return im
if len(sys.argv) == 5:
    draw(Image.open(src).convert('RGB'), float(sys.argv[4])).save(out, quality=93); print(out); sys.exit()
q = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'csv=p=0', src], text=True).strip().split(',')
W, H = int(q[0]), int(q[1]); a, b = q[2].split('/'); fps = int(a)/int(b)
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', q[2], '-i', '-', '-i', src,
    '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
n = 0
while len(buf := rd.stdout.read(W*H*3)) == W*H*3:
    wr.stdin.write(draw(Image.frombytes('RGB', (W, H), buf), n/fps).tobytes()); n += 1
wr.stdin.close()
if rd.wait() or wr.wait(): sys.exit('ffmpeg failed')
print(out, n, 'frames')
