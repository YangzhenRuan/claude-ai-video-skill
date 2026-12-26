"""How much the picture changes, per 0.125 s. Run it on the reference and on ours, and compare the climax.
usage: motion.py <video> [video ...]   (example: a reference peaked at 29 on impact and stayed 13-22 for 0.75 s; a weak cut fell to 2.4 there)
Also lists frozen frames, which show a bad join."""
import subprocess, sys, numpy as np
for f in sys.argv[1:]:
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', 'fps=24,scale=90:160,format=gray', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, 160, 90).astype(int); d = np.abs(np.diff(a, axis=0)).mean((1, 2))
    print(f); print('  ' + ' '.join(f'{i/24:.2f}:{d[i:i+3].mean():.0f}' for i in range(0, len(d), 3)))
    print('  peak %.1f at %.2f s; frozen frames: %s' % (d.max(), d.argmax()/24, [i for i, v in enumerate(d) if v < .1][:12]))
