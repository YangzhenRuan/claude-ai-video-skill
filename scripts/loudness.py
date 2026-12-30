#!/usr/bin/env python3
"""Set a clip's loudness by measurement (default -14 LUFS integrated), picture untouched.
usage: loudness.py <in.mp4> <out.mp4> [target, default -14]
One loudnorm pass often lands 2-4 LU short on peaky sound (taps, crinkles, a slam): the limiter eats the gain. So: gain, limiter
at -2 dBFS, measure again, correct the gain, up to 4 times or until within 0.4 LU (very peaky sound can still stop about 1 LU short). Prints the result. You still cannot hear it."""
import sys, subprocess

def lufs(p):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(e.split('Summary:')[-1].split('I:')[1].split('LUFS')[0])

src, out = sys.argv[1], sys.argv[2]
target = float(sys.argv[3]) if len(sys.argv) > 3 else -14.0
g = target - lufs(src)
for _ in range(4):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', f'volume={g:.2f}dB,alimiter=limit=0.79:attack=2:release=60:level=false',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', out], check=True)
    i = lufs(out)
    if abs(i - target) < 0.4: break
    g += target - i
print(f'{out}: {i:.1f} LUFS (gain {g:+.1f} dB)')
