"""Set text in the brand's two fonts (brand.json "fonts": "serif" for headings, "sans" for small text) by rendering it in headless Chrome.
mask(lines, size) -> greyscale PIL image, white text on black, cropped. lines = [[text, relative size, 'serif' | 'sans'], ...]"""
import html, os, subprocess, tempfile
from PIL import Image
import brand
_F = brand.cfg()['fonts']; SERIF, SANS = brand.path(_F['serif']), brand.path(_F['sans']); WEIGHT = _F.get('sans_weight', 650)
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
TEXTMASK = os.environ.get('SITEFONT_TEXTMASK')   # if headless Chrome hangs (2026-12-25): swiftc -O -o textmask textmask.swift, then set this to its path; same fonts, no browser
def _shoot(rows, width, height):
    url = lambda p: 'file://' + os.path.realpath(p)
    page = f'''<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:serif1;src:url("{url(SERIF)}")}}
@font-face{{font-family:sans1;src:url("{url(SANS)}");font-weight:100 1000}}
body{{margin:60px;background:#000;color:#fff;text-align:center;white-space:nowrap;line-height:1}}
.serif{{font-family:serif1,monospace}} .sans{{font-family:sans1,monospace;font-weight:{WEIGHT};letter-spacing:.01em}}</style>{rows}'''
    with tempfile.TemporaryDirectory() as t:
        h, p = os.path.join(t, 'a.html'), os.path.join(t, 'a.png'); open(h, 'w', encoding='utf8').write(page)
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', f'--user-data-dir={t}/profile', '--allow-file-access-from-files',
            f'--window-size={round(width)},{round(height)}', '--virtual-time-budget=3000', f'--screenshot={p}', 'file://'+h],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=50)
        im = Image.open(p).convert('L'); im.load()
    return im
def mask(lines, size=170, gap=.16):
    if TEXTMASK:
        with tempfile.TemporaryDirectory() as t:
            args = [str(x) for l in lines for x in (l[0], l[1], l[2] if len(l) > 2 else 'serif')]
            subprocess.run([TEXTMASK, SERIF, SANS, t+'/a.png', str(round(size*16)), str(round(size*(sum(l[1] for l in lines)*1.3+len(lines)*gap+1.5))), str(size), str(gap), *args], check=True, stdout=subprocess.DEVNULL, timeout=20)
            im = Image.open(t+'/a.png').convert('L'); im.load()
        return im.crop(im.getbbox())
    rows = ''.join(f'<div class="{l[2] if len(l) > 2 else "serif"}" style="font-size:{size*l[1]:.1f}px;margin-bottom:{size*gap:.1f}px">{html.escape(l[0])}</div>' for l in lines)
    im = _shoot(rows, size*16, size*(sum(l[1] for l in lines)*1.3+len(lines)*gap+1.5))
    return im.crop(im.getbbox())
def on_baseline(texts, style='serif', size=200):
    """One mask per text, cropped at the sides only, so words with and without descenders line up. Returns (masks, baseline y, x-height)."""
    box = 2*size; every = list(texts)+['H', 'x']
    im = _shoot(''.join(f'<div class="{style}" style="font-size:{size}px;line-height:{box}px;height:{box}px">{html.escape(t)}</div>' for t in every), size*16, box*len(every)+120)
    cut = [im.crop((0, 60+i*box, im.width, 60+(i+1)*box)) for i in range(len(every))]
    base, x = cut[-2].getbbox()[3], cut[-1].getbbox()
    return [c.crop((c.getbbox()[0], 0, c.getbbox()[2], box)) for c in cut[:-2]], base, x[3]-x[1]
if __name__ == '__main__':
    import json, sys; mask(json.loads(sys.argv[1])).save(sys.argv[2])
