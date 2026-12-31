#!/usr/bin/env python3
"""Look at a reference clip without downloading the video, as one sheet of small pictures plus title, views and length.
YouTube: the preview pictures shown when you drag the progress bar (about one a second). TikTok: the moving cover (a few frames) and the still cover.
usage: look.py <youtube id or link, or tiktok link> <out.jpg>"""
import io, json, re, sys, urllib.request
from PIL import Image
UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36', 'Accept-Language': 'en-US,en'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=25).read()
def tiktok(link, out):
    h = get(link).decode('utf-8', 'replace'); m = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', h, re.S)
    it = ((json.loads(m[1]) if m else {}).get('__DEFAULT_SCOPE__', {}).get('webapp.video-detail', {}).get('itemInfo') or {}).get('itemStruct') or {}; v = it.get('video') or {}
    if not v: sys.exit('TikTok did not show this page; judge it from another clip')
    s = it.get('stats', {}); print(f"{it.get('id')} | {it.get('desc', '')[:120]} | {v.get('duration')} s | {s.get('playCount')} views, {s.get('shareCount')} shares, {s.get('commentCount')} comments")
    pics = []
    for k in ('dynamicCover', 'cover'):
        try: im = Image.open(io.BytesIO(get(v[k])))
        except Exception: continue
        for i in range(getattr(im, 'n_frames', 1)): im.seek(i); pics.append(im.convert('RGB').resize((200, 356)))
    if not pics: sys.exit('no cover pictures')
    sheet = Image.new('RGB', (200*len(pics), 356)); [sheet.paste(t, (200*i, 0)) for i, t in enumerate(pics)]; sheet.save(out, quality=88)
    print(f'{len(pics)} cover pictures, usually only the first second or so: the whole clip was not seen, say so in the notes'); print(out, sheet.size)
def main():
    if 'tiktok.com' in sys.argv[1]: return tiktok(sys.argv[1], sys.argv[2])
    vid = re.search(r'([\w-]{11})(?:[?&/].*)?$', sys.argv[1]).group(1); h = get(f'https://www.youtube.com/watch?v={vid}').decode('utf-8', 'replace'); g = lambda k: (re.search(k, h) or [None, '?'])[1]
    title = g(r'"title":"((?:[^"\\]|\\.)*)","lengthSeconds"'); secs = g(r'"lengthSeconds":"(\d+)"'); views = g(r'"viewCount":"(\d+)"'); print(f'{vid} | {title} | {secs} s | {views} views')
    tiles, covers = [], []; m = re.search(r'"playerStoryboardSpecRenderer":\{"spec":"([^"]+)"', h)
    if m:
        p = json.loads(f'"{m[1]}"').split('|'); lv = len(p)-2; w, hh, n, cols, rows, ms, name, sig = p[-1].split('#'); w, hh, n, cols, rows = map(int, (w, hh, n, cols, rows))
        for s in range((n-1)//(cols*rows)+1):
            im = Image.open(io.BytesIO(get(p[0].replace('$L', str(lv)).replace('$N', name.replace('$M', str(s)))+'&sigh='+sig))).convert('RGB')
            tiles += [im.crop((c*w, r*hh, (c+1)*w, (r+1)*hh)) for r in range(im.height//hh) for c in range(im.width//w)]
        tiles = tiles[:n]; print(f'{len(tiles)} preview pictures, one every {int(ms)/1000 if int(ms) else "?"} s')
    if tiles and tiles[0].width > tiles[0].height: c = tiles[0].width/2; q = tiles[0].height*9/32; tiles = [t.crop((round(c-q), 0, round(c+q), t.height)) for t in tiles]          # old small strips carry black bars
    small = bool(tiles) and tiles[0].width < 90
    if small: print('the strip is tiny: cover pictures added at the end')
    if not tiles or small:
        for k in ('0', '1', '2', '3'):
            try: covers.append(Image.open(io.BytesIO(get(f'https://i.ytimg.com/vi/{vid}/hq{k if k != "0" else "default"}.jpg'))).convert('RGB').crop((139, 0, 341, 360)))
            except Exception: pass
        if not tiles: tiles, covers = covers, []; print(f'no preview strip; {len(tiles)} cover pictures only: say in the notes that the whole clip was not seen')
    step = max(1, -(-len(tiles)//36)); tiles = tiles[::step]+covers; tiles = [t.resize((150, 267)) for t in tiles] if small else tiles; cols = min(12, len(tiles)); w, hh = tiles[0].size; z = max(1, 150/w); w, hh = round(w*z), round(hh*z); sheet = Image.new('RGB', (cols*w, -(-len(tiles)//cols)*hh))
    for i, t in enumerate(tiles): sheet.paste(t.resize((w, hh)), (i % cols*w, i//cols*hh))
    sheet.save(sys.argv[2], quality=85); print(sys.argv[2], sheet.size)
main()
