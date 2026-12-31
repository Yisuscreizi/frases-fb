import sys, subprocess, numpy as np, cv2
W, H = 1080, 1920
_yy, _xx = np.mgrid[0:H, 0:W]
_vig = (1 - 0.22 * (((_xx - W / 2) / (H / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2) ** 1.5).clip(0.7, 1).astype(np.float32)[..., None]
_rng = np.random.default_rng(7)
def post_real(bg):
    f = bg.astype(np.float32)
    small = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    hi = np.clip(small - 225, 0, None)
    bloom = cv2.GaussianBlur(hi, (0, 0), 9) * 0.8 + cv2.GaussianBlur(hi, (0, 0), 25) * 0.5
    f += cv2.resize(bloom, (W, H), interpolation=cv2.INTER_LINEAR)
    # aberración cromática leve (rojo y azul se separan en los bordes)
    M1 = np.float32([[1.003, 0, -W * 0.0015], [0, 1.003, -H * 0.0015]]); M2 = np.float32([[0.997, 0, W * 0.0015], [0, 0.997, H * 0.0015]])
    f[..., 0] = cv2.warpAffine(f[..., 0], M1, (W, H), borderMode=cv2.BORDER_REFLECT)
    f[..., 2] = cv2.warpAffine(f[..., 2], M2, (W, H), borderMode=cv2.BORDER_REFLECT)
    # contraste tipo película
    f = 255 * (1 / (1 + np.exp(-(f / 255 - 0.5) * 3.6)) - 0.142) / 0.716
    f *= _vig
    f += _rng.normal(0, 3.0, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
    return np.clip(f, 0, 255).astype(np.uint8)


src, dst = sys.argv[1], sys.argv[2]
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
e = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
while True:
    raw = p.stdout.read(W * H * 3)
    if len(raw) < W * H * 3: break
    e.stdin.write(post_real(np.frombuffer(raw, np.uint8).reshape(H, W, 3)).tobytes())
e.stdin.close(); e.wait(); print('OK')
