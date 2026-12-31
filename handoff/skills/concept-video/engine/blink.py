# blink.py FILM.mp4 ... : objects that are missing for 1 to 20 frames. A block loses its ink in one frame and has it back in one frame; a normal fade needs 21 frames.
import subprocess, sys, numpy as np
W, H, R = 64, 36, 30
def film(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-an', '-vf', f'fps={R},scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, W * H).astype(np.int16); d = np.diff(F, axis=0); out = []; last = -99
    for i in np.where((d >= 6).sum(1) >= 3)[0]:
        gone = d[i] >= 6
        for k in range(1, 21):
            if i + k >= len(d): break
            back = gone & (d[i + k] <= -5) & (F[i + k + 1] <= F[i] + 4)
            if back.sum() >= 3 and back.sum() >= .5 * gone.sum():
                if i - last > 3: out.append((i / R, k))
                last = i + k; break
    return out
for f in sys.argv[1:]:
    o = film(f); print(f.split('/')[-1][:-4], len(o), 'places,', sum(k for _, k in o), 'frames |', ' '.join(f'{int(t // 60)}:{t % 60:04.1f}({k})' for t, k in o[:14]), flush=True)
