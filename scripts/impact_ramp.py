"""Give the crash its punch: speed ramp with real motion blur, camera shake, heavier hit sound. No credits.
usage: impact_ramp.py <in.mp4> <out.mp4> [spec.json]
spec: {"hit": 0.90, "ramp": [[start, end, speed], ...]} in source seconds, pieces joined end to end. Without it, defaults tuned on one 5 s crash clip are used.
Find the hit time with motion.py first. 720x1280 only; takes about 50 s for a 5 s clip."""
import json, subprocess, sys, wave, os, tempfile, numpy as np
from PIL import Image
src, out = sys.argv[1:3]; W, H, F, UP = 720, 1280, 24, 4
RAMP = [(0, .45, .60), (.45, .90, 1.10), (.90, 1.38, 3.4), (1.38, 1.92, 2.1), (1.92, 2.45, 1.35), (2.45, 2.80, .9), (2.80, 4.35, 1.0)]  # source start, end, speed
HIT = .90
if len(sys.argv) > 3: spec = json.load(open(sys.argv[3])); RAMP, HIT = spec['ramp'], spec['hit']
raw = subprocess.run(['ffmpeg', '-v', 'error', '-t', str(RAMP[-1][1]+.25), '-i', src, '-vf', f'fps={F},minterpolate=fps={F*UP}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
v = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); top = len(v)-1
edges = [0.]
for a, b, s in RAMP: edges.append(edges[-1]+(b-a)/s)
def t_src(t):                                      # output time -> source time
    for (a, b, s), e in zip(RAMP, edges):
        if t < e+(b-a)/s: return a+(t-e)*s
    return RAMP[-1][1]
hit = next(e+(HIT-a)/s for (a, b, s), e in zip(RAMP, edges) if a <= HIT < b or HIT == a)
rng = np.random.default_rng(7); n = int(edges[-1]*F); enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(F), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out+'.v.mp4'], stdin=subprocess.PIPE)
kick = [(0, 34), (-26, -22), (20, 16), (-13, 12), (9, -8), (-6, 5), (4, -3), (-2, 2)]   # px per frame after the hit
for i in range(n):
    t = i/F; k = np.linspace(0, .6/F, 7); idx = sorted({min(top, round(t_src(t+d)*F*UP)) for d in k})   # 216 degree shutter
    f = v[idx].astype(np.float32).mean(0); j = i-round(hit*F)
    if j < 0: amp = 5*max(0, t/hit)**2; dx, dy = rng.uniform(-amp, amp, 2); z = 1.02
    elif j < len(kick): dx, dy = kick[j]; z = 1.02+.085*np.exp(-j/3.2)
    else: dx = dy = 0; z = 1.02+.085*np.exp(-j/3.2)
    if j in (0, 1): f = f*(1.16 if j == 0 else 1.07)
    w, h = W/z, H/z; x = np.clip((W-w)/2+dx, 0, W-w); y = np.clip((H-h)/2+dy, 0, H-h)
    im = Image.fromarray(f.clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC, box=(x, y, x+w, y+h)); enc.stdin.write(im.tobytes())
enc.stdin.close(); enc.wait()
R = 48000; pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; a = np.frombuffer(pcm, np.float32)
N = int(n/F*R); m = np.zeros(N+R); h0 = int(hit*R)
ap = subprocess.run(['ffmpeg', '-v', 'error', '-t', str(HIT), '-i', src, '-ac', '1', '-ar', str(R), '-af', f'atempo={max(.5, HIT/hit):.4f}', '-f', 'f32le', '-'], capture_output=True, check=True).stdout; ap = np.frombuffer(ap, np.float32)[:h0]
m[:len(ap)] += ap*np.linspace(.8, 1.15, len(ap))
s0 = int((HIT-.05)*R); tail = a[s0:s0+N-h0+R//20]; m[h0-R//20:h0-R//20+len(tail)] += tail*1.25
q = np.arange(int(.75*R))/R; thump = np.sin(2*np.pi*(36*q+(95-36)*.07*(1-np.exp(-q/.07))))*np.exp(-q/.17)*.75
noise = rng.normal(0, 1, len(q)); noise = np.convolve(noise, np.ones(28)/28, 'same'); noise = noise/np.abs(noise).max()*np.exp(-q/.09)*.5
m[h0:h0+len(q)] += thump+noise; m = m[:N]; m = np.tanh(m*1.05); m[-R//20:] *= np.linspace(1, 0, R//20)
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, 'a.wav')
    with wave.open(p, 'wb') as g: g.setnchannels(1); g.setsampwidth(2); g.setframerate(R); g.writeframes((m*.89*32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out+'.v.mp4', '-i', p, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ac', '2', '-shortest', '-movflags', '+faststart', out], check=True)
os.remove(out+'.v.mp4'); print(f'{n/F:.2f} s, hit at {hit:.2f} s')
