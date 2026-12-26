#!/usr/bin/env python3
"""Find the frames where a hand presses down (tap, bell, button), so cuts and dings land on contact.
usage: press_frames.py <video> <x0> <y0> <x1> <y1> [fps=30]
Box = the back of the hand and fingers (not the object pressed), in video pixels. Prints the hand height per frame
(bigger = lower, 0 = first frame) and the contact frames: back at the pressed-down level after a lift of 4+ px.
Check them on a strip of crops before cutting.
Cut contact-to-contact: the hand is in the same pose at every contact, so the jump hides under the cut."""
import sys, subprocess, numpy as np
if len(sys.argv) < 6: sys.exit(__doc__)
src = sys.argv[1]; x0, y0, x1, y1 = map(int, sys.argv[2:6]); fps = int(sys.argv[6]) if len(sys.argv) > 6 else 30
w, h = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src], text=True).split(','))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps={fps},format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, h, w)[:, y0:y1, x0:x1].astype(np.float32)
win = np.outer(np.hanning(F.shape[1]), np.hanning(F.shape[2]))
def dy(a, b):
    a = a - a.mean(); b = b - b.mean()
    R = np.fft.fft2(a*win) * np.conj(np.fft.fft2(b*win)); R /= np.abs(R) + 1e-6
    r = np.fft.ifft2(R).real; H = r.shape[0]; y, x = np.unravel_index(r.argmax(), r.shape)
    m, c, p = r[(y-1) % H, x], r[y, x], r[(y+1) % H, x]; d = m - 2*c + p
    y = y + (0 if d == 0 else .5*(m-p)/d)
    return y - H if y > H/2 else y
Y = np.convolve([dy(f, F[0]) for f in F], [.25, .5, .25], 'same')
down = np.percentile(Y, 90)   # the pressed-down level
hits, low = [], None
for i in range(1, len(Y)-1):
    low = Y[i] if low is None else min(low, Y[i])
    if Y[i] >= Y[i-1] and Y[i] > Y[i+1] - .3 and Y[i] - low >= 4 and Y[i] > Y[i+1] and Y[i] >= down - 3:
        j = i
        while j > 0 and Y[j-1] > Y[i] - 1: j -= 1
        hits.append(j); low = None
for i, v in enumerate(Y): print(f'{i:4d} {i/fps:6.2f} {v:6.1f}')
print('contact frames:', hits)
print('contact seconds:', [round(i/fps, 2) for i in hits])
