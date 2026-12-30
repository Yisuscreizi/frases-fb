# empalmar.py base.mp4 salida.mp4 parche1.mp4:f0 [parche2.mp4:f0 ...]   (f0 = primer frame 1-based del parche)
import sys, subprocess
base, out = sys.argv[1], sys.argv[2]
pat = [(p.rsplit(':', 1)[0], int(p.rsplit(':', 1)[1])) for p in sys.argv[3:]]
def nfr(f): return int(subprocess.check_output(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f]).strip())
N = nfr(base); FPS = 30
parts = []; cur = 1
for f, f0 in sorted(pat, key=lambda x: x[1]):
    n = nfr(f)
    if f0 > cur: parts.append((base, cur, f0 - 1))
    parts.append((f, None, None)); cur = f0 + n
if cur <= N: parts.append((base, cur, N))
ins = []; fl = []
for i, (f, a, b) in enumerate(parts):
    ins += ['-i', f]
    if a is None: fl.append(f'[{i}:v]setpts=PTS-STARTPTS[v{i}]')
    else: fl.append(f'[{i}:v]trim=start_frame={a-1}:end_frame={b},setpts=PTS-STARTPTS[v{i}]')
fl.append(''.join(f'[v{i}]' for i in range(len(parts))) + f'concat=n={len(parts)}:v=1:a=0[v]')
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fl), '-map', '[v]', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], check=True)
print('OK', N, nfr(out))
