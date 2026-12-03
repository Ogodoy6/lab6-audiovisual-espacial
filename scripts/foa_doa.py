"""Mapa de energia direcional (estilo EnergyVisualizer) a partir do vetor intensidade FOA AmbiX.
Uso: foa_doa.py entrada.wav saida.png titulo [rot_graus]"""
import sys, json
import numpy as np, soundfile as sf
from scipy.signal import stft
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

path, png, title = sys.argv[1:4]
x, fs = sf.read(path)
W, Y, Z, X = x.T  # AmbiX: ACN (W, Y, Z, X), SN3D
nper = 2048
f, t, SW = stft(W, fs, nperseg=nper)
_, _, SX = stft(X, fs, nperseg=nper)
_, _, SY = stft(Y, fs, nperseg=nper)
band = (f > 200) & (f < 4000)
Ix = np.real(np.conj(SW) * SX)[band]
Iy = np.real(np.conj(SW) * SY)[band]
E = (np.abs(SW) ** 2)[band]
az = np.degrees(np.arctan2(Iy, Ix))  # + = esquerda (convenção Ambisonics)
# difusividade aproximada: 1 - |I| / E (normalizada)
nb = 72
edges = np.linspace(-180, 180, nb + 1)
H = np.zeros((nb, len(t)))
for j in range(len(t)):
    H[:, j], _ = np.histogram(az[:, j], bins=edges, weights=E[:, j])
# suavização temporal (≈0,5 s) e normalização por quadro
k = 11
Hs = np.apply_along_axis(lambda v: np.convolve(v, np.ones(k) / k, "same"), 1, H)
fe = Hs.sum(0)
act = fe > np.percentile(fe, 35)
Hn = Hs / (Hs.max(0, keepdims=True) + 1e-20)
Hn[:, ~act] = 0

hist = H[:, act].sum(1)
centers = (edges[:-1] + edges[1:]) / 2

fig = plt.figure(figsize=(10, 4.2))
gs = fig.add_gridspec(1, 2, width_ratios=[4, 1], wspace=.05)
ax = fig.add_subplot(gs[0])
ax.imshow(Hn, aspect="auto", origin="lower", extent=[t[0], t[-1], -180, 180], cmap="magma", interpolation="nearest")
for yv, nm in [(0, "F 0°"), (-90, "D −90°"), (90, "E +90°"), (180, "T 180°"), (-180, "")]:
    ax.axhline(yv, color="w", lw=.5, ls=":")
ax.set_yticks([-180, -90, 0, 90, 180]); ax.set_yticklabels(["T", "D (dir.)", "F", "E (esq.)", "T"])
ax.set_xlabel("tempo (s)"); ax.set_ylabel("azimute estimado")
ax.set_title(title, fontsize=10)
ax2 = fig.add_subplot(gs[1], sharey=ax)
ax2.barh(centers, hist / hist.max(), height=360 / nb, color="#444")
ax2.set_xlabel("energia total"); plt.setp(ax2.get_yticklabels(), visible=False)
fig.savefig(png, dpi=150, bbox_inches="tight")

# picos do histograma (direções dominantes)
hh = np.convolve(np.r_[hist[-2:], hist, hist[:2]], np.ones(5) / 5, "valid")
pk = [i for i in range(nb) if hh[i] >= hh[i - 1] and hh[i] >= hh[(i + 1) % nb] and hh[i] > .25 * hh.max()]
print(json.dumps({"picos_az": [round(float(centers[i])) for i in pk], "rel": [round(float(hh[i] / hh.max()), 2) for i in pk]}))
