#!/usr/bin/env python3
"""Fade product names in over close-ups, moving with the product. Brand fonts: serif name, small sans line under it.
usage: add_names.py <in.mp4> <names.json> <out.mp4>
names.json: [{"name":"Ellie","sub":"THE BERRY ÉCLAIR","x":168,"start":3.75,"end":5.30,"y0":180,"y1":188}]
x = centre, y0/y1 = top of the 180 px text block at start/end, in pixels of a 720-wide video."""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageFilter
import sitefont
if len(sys.argv) != 4: sys.exit(__doc__)
src, spec, out = sys.argv[1:]
if os.path.abspath(src) == os.path.abspath(out): sys.exit('output must differ from input')
def probe(entries, *a):
    return subprocess.check_output(['ffprobe', '-v', 'error', *a, '-show_entries', entries, '-of', 'csv=p=0', src], text=True).strip()
dur = float(probe('format=duration')); vw = int(probe('stream=width', '-select_streams', 'v:0').split(',')[0]); k = vw / 720
W, H = round(420*k), round(180*k)
spec = json.load(open(spec, encoding='utf8'))
if not spec: sys.exit('names.json is empty')
names, subs = (sitefont.on_baseline([t[k] for t in spec], f) for k, f in (('name', 'serif'), ('sub', 'sans')))   # one Chrome render per font
args, fc, last = [], [], '0:v'
with tempfile.TemporaryDirectory() as tmp:
    for n, t in enumerate(spec, 1):
        a, b = t['start'], t['end']
        if not 0 <= a < b <= dur + .05: sys.exit(f"{t['name']}: bad times {a}-{b} (video is {dur:.2f} s)")
        al = Image.new('L', (W, H), 0)
        for (masks, base, _), px, y in ((names, 92, 88), (subs, 25, 128)):   # y = baseline
            m, r = masks[n-1], px*k/200
            m = m.resize((max(1, round(m.width*r)), round(m.height*r)), Image.LANCZOS); al.paste(m, (round((W-m.width)/2), round(y*k-base*r)), m)
        if al.getbbox()[0] == 0 or al.getbbox()[2] == W: sys.exit(f"{t['name']}: text is wider than its {W} px block")
        txt = Image.new('RGBA', (W, H), (255, 255, 255, 0)); txt.putalpha(al)
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        for m in (al.filter(ImageFilter.GaussianBlur(9*k)).point(lambda v: int(v*.9)), al.filter(ImageFilter.GaussianBlur(2*k)).point(lambda v: int(v*.55))):
            l = Image.new('RGBA', (W, H), (45, 28, 18, 255)); l.putalpha(m); im = Image.alpha_composite(im, l)
        p = os.path.join(tmp, f'{n}.png'); Image.alpha_composite(im, txt).save(p)
        args += ['-loop', '1', '-framerate', '24', '-t', f'{dur:.3f}', '-i', p]
        x, y0, y1 = round(t['x']*k - W/2), t['y0']*k, t['y1']*k
        fc.append(f'[{n}:v]format=rgba,fade=in:st={a}:d=0.25:alpha=1,fade=out:st={b-.15:.3f}:d=0.15:alpha=1[t{n}]')
        fc.append(f"[{last}][t{n}]overlay=x={x}:y='{y0:.1f}+({y1-y0:.1f})*clip((t-{a})/{b-a:.3f},0,1)':enable='between(t,{a},{b})':eof_action=pass[v{n}]")
        last = f'v{n}'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, *args, '-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-map', '0:a?',
        '-r', '24', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', '-t', f'{dur:.3f}', out], check=True)
print(out)
