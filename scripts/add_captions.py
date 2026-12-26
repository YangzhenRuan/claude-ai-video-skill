#!/usr/bin/env python3
"""Fade short captions in and out over a clip (hook line at the start, names or punchline later).
usage: add_captions.py <in.mp4> <captions.json> <out.mp4>
captions.json: [{"lines":["never leave this","in a parked car"],"style":"hook","y":150,"start":0.2,"end":4.6}]
Fonts are the brand's (sitefont.py): "hook" and "name" use the serif font, "sub" is a small line in the sans font. "size" overrides.
x (default 360, centre) and y (top of the first line) are in pixels of a 720-wide video. "shadow": false for dark backgrounds; "shadow_strength": 1.6 for bright sky."""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageFilter
import sitefont
if len(sys.argv) != 4: sys.exit(__doc__)
src, spec, out = sys.argv[1:]
if os.path.abspath(src) == os.path.abspath(out): sys.exit('output must differ from input')
def probe(entries, *a):
    return subprocess.check_output(['ffprobe', '-v', 'error', *a, '-show_entries', entries, '-of', 'csv=p=0:s=x', src], text=True).strip().rstrip('x')
vw, vh = map(int, probe('stream=width,height', '-select_streams', 'v:0').split('x')[:2]); dur = float(probe('format=duration')); k = vw/720
SIZE = {'hook': 50, 'name': 58}
args, fc, last = [], [], '0:v'
with tempfile.TemporaryDirectory() as tmp:
    for n, t in enumerate(json.load(open(spec, encoding='utf8')), 1):
        a, b = t['start'], t['end']
        if not 0 <= a < b <= dur + .05: sys.exit(f"caption {n}: bad times {a}-{b} (video is {dur:.2f} s)")
        size = t.get('size', SIZE[t.get('style', 'hook')]); x = t.get('x', 360)*k; y = t['y']*k
        rows = [[line, 1, 'serif'] for line in t['lines']] + ([[t['sub'], t.get('sub_size', 24)/size, 'sans']] if t.get('sub') else [])
        m = sitefont.mask(rows, 170, t.get('gap', .16))
        f = size*k/170; m = m.resize((max(1, round(m.width*f)), max(1, round(m.height*f))), Image.LANCZOS)
        if x-m.width/2 < 24*k or x+m.width/2 > vw-24*k: sys.exit(f'caption {n} is too wide ({m.width/k:.0f} of 720): make "size" smaller')
        al0 = Image.new('L', (vw, vh), 0); al0.paste(m, (round(x-m.width/2), round(y)))
        txt = Image.merge('RGBA', [Image.new('L', al0.size, 255)]*3 + [al0])
        im = txt
        if t.get('shadow', True):
            al = txt.getchannel('A'); im = Image.new('RGBA', txt.size, (0, 0, 0, 0))
            q = t.get('shadow_strength', 1)
            for r, o in ((14*k, min(1, .55*q)), (3*k, min(1, .45*q))): im = Image.alpha_composite(im, Image.merge('RGBA', [Image.new('L', al.size, 0)]*3+[al.filter(ImageFilter.GaussianBlur(r)).point(lambda v, o=o: int(v*o))]))
            im = Image.alpha_composite(im, txt)
        im.save(f'{tmp}/{n}.png'); args += ['-loop', '1', '-t', f'{dur:.3f}', '-i', f'{tmp}/{n}.png']
        fi, fo = t.get('fade_in', .25), t.get('fade_out', .2)
        fc.append(f'[{n}:v]format=rgba,fade=t=in:st={a}:d={fi}:alpha=1,fade=t=out:st={b-fo:.3f}:d={fo}:alpha=1[c{n}];[{last}][c{n}]overlay=0:0:enable=\'between(t,{a},{b})\'[v{n}]'); last = f'v{n}'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, *args, '-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-map', '0:a?', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', '-t', f'{dur:.3f}', out], check=True)
print(out)
