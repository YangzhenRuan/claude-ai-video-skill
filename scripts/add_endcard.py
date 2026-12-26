#!/usr/bin/env python3
"""Append a 2-second end card: the logo and the site address on the brand background (brand.json "logo", "url", "endcard"). Run after add_names.py.
usage: add_endcard.py <in.mp4> <out.mp4> [seconds=2.2] ["LINE UNDER THE SITE"]"""
import os, subprocess, sys, tempfile
from PIL import Image
import sitefont, brand
if len(sys.argv) not in (3, 4, 5): sys.exit(__doc__)
src, out = sys.argv[1:3]; hold = float(sys.argv[3]) if len(sys.argv) > 3 else 2.2; note = sys.argv[4] if len(sys.argv) > 4 else ''
if os.path.abspath(src) == os.path.abspath(out): sys.exit('output must differ from input')
B = brand.cfg(); LOGO, URL = brand.path(B['logo']), B['url']; E = B.get('endcard', {}); BG, INK = E.get('background', '#ffffff'), E.get('text', '#222222')
def probe(entries, stream=None):
    a = ['-select_streams', stream] if stream else []
    return subprocess.check_output(['ffprobe', '-v', 'error', *a, '-show_entries', entries, '-of', 'csv=p=0:s=x', src], text=True).strip().rstrip('x')
w, h = map(int, probe('stream=width,height', 'v:0').split('x')[:2]); dur = float(probe('format=duration')); k = w/720; X = .35
has_audio = bool(probe('stream=index', 'a'))
def put(text, px, y):                               # brand body font, centred
    m = sitefont.mask([[text, 1, 'sans']], 240); r = px*k/240; m = m.resize((round(m.width*r), round(m.height*r)), Image.LANCZOS)
    card.paste(Image.new('RGB', m.size, INK), (round((w-m.width)/2), round(y)), m)
card = Image.new('RGB', (w, h), BG)
logo = Image.open(LOGO).convert('RGBA'); logo = logo.crop(logo.getchannel('A').getbbox())
s = min(430*k/logo.width, 430*k/logo.height); logo = logo.resize((round(logo.width*s), round(logo.height*s)), Image.LANCZOS)
gap = 56*k; top = round((h - logo.height - gap - 42*k)/2 - 30*k)
card.paste(logo, ((w-logo.width)//2, top), logo)
put(URL, 44, top+logo.height+gap)
if note: put(note, 31, top+logo.height+gap+80*k)
with tempfile.TemporaryDirectory() as t:
    p = os.path.join(t, 'card.png'); card.save(p); total = dur - X + hold
    fc = (f'[0:v]fps=24,settb=AVTB,format=yuv420p,setsar=1[a];[1:v]fps=24,settb=AVTB,format=yuv420p,setsar=1[b];'
          f'[a][b]xfade=transition=fade:duration={X}:offset={dur-X-.05:.3f}[v]')
    m = ['-map', '[v]']
    if has_audio:
        fc += f';[0:a]afade=out:st={dur-.6:.3f}:d=0.6,apad=whole_dur={total:.3f}[au]'; m += ['-map', '[au]', '-c:a', 'aac', '-b:a', '192k']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-loop', '1', '-framerate', '24', '-t', str(hold), '-i', p, '-filter_complex', fc, *m,
        '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-t', f'{total:.3f}', out], check=True)
print(out)
