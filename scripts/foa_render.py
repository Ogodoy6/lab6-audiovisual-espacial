"""Rotação (yaw) de FOA AmbiX e decodificação binaural por alto-falantes virtuais + HRIR KEMAR (MIT).
Equivale à cadeia IEM SceneRotator -> BinauralDecoder, feita em Python para ser reprodutível.
Uso: foa_render.py entrada.wav prefixo_saida kemar.npz"""
import sys, json
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, fftconvolve

src, prefix, hrtf = sys.argv[1:4]
x, fs = sf.read(src)
assert fs == 48000 and x.shape[1] == 4
W, Y, Z, X = x.T  # AmbiX ACN/SN3D

d = np.load(hrtf)
ir = resample_poly(d["ir"].astype(float), 160, 147, axis=1)  # 44,1 kHz -> 48 kHz; (n, taps, 2)
dirs = d["src"][:, :2].astype(float)  # az (+ = esquerda), el

def nearest(az, el):
    da = np.abs((dirs[:, 0] - az + 180) % 360 - 180)
    return int(np.argmin(da * np.cos(np.radians(el)) + np.abs(dirs[:, 1] - el)))

# alto-falantes virtuais: anel de 8 no plano horizontal, 4 a +40°, 4 a -40°, 1 no zênite
want = [(a, 0) for a in range(0, 360, 45)] + [(a, 40) for a in (0, 90, 180, 270)] + \
       [(a, -40) for a in (45, 135, 225, 315)] + [(0, 90)]
idx = [nearest(a, e) for a, e in want]
spk = np.radians(dirs[idx])
az, el = spk[:, 0], spk[:, 1]
Ymat = np.stack([np.ones_like(az), np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)])  # SN3D, ACN
D = np.linalg.pinv(Ymat)  # (L, 4)
g1 = 0.577  # ponderação max-rE de 1ª ordem (3D)
D = D * np.array([1, g1, g1, g1])

def rotate(theta_deg):
    t = np.radians(theta_deg)  # anti-horário visto de cima: fonte em φ vai para φ+θ
    Xr = X * np.cos(t) - Y * np.sin(t)
    Yr = X * np.sin(t) + Y * np.cos(t)
    return np.column_stack([W, Yr, Z, Xr])

def binaural(foa):
    feeds = foa @ D.T  # (n, L)
    out = np.zeros((len(foa) + ir.shape[1] - 1, 2))
    for i, k in enumerate(idx):
        for ch in range(2):
            out[:, ch] += fftconvolve(feeds[:, i], ir[k, :, ch])
    return out[: len(foa)]

renders = {}
for th in (0, 90, 180, 270):
    r = rotate(th)
    sf.write(f"{prefix}_foa_rot{th:03d}.wav", r, fs, subtype="PCM_24")
    renders[th] = binaural(r)
peak = max(np.abs(b).max() for b in renders.values())
gain = 10 ** (-1 / 20) / peak  # mesmo ganho em todas as versões (pico -1 dBFS) para comparar
info = {}
for th, b in renders.items():
    b = b * gain
    sf.write(f"{prefix}_binaural_rot{th:03d}.wav", b, fs, subtype="PCM_24")
    e = (b ** 2).mean(0)
    info[th] = round(float(10 * np.log10(e[0] / e[1])), 1)
print(json.dumps({"ild_L_menos_R_dB": info, "falantes_virtuais": [[round(float(a)), round(float(b))] for a, b in dirs[idx]]}))
