"""Mapa polar de energia por azimute para as quatro rotações de cada tomada."""
import sys, numpy as np, soundfile as sf
from scipy.signal import stft
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
out = sys.argv[1]
fig, axs = plt.subplots(2, 4, subplot_kw=dict(projection="polar"), figsize=(11, 7))
for r, (take, lab) in enumerate([("masc", "Masculina"), ("fem", "Feminina")]):
    for c, th in enumerate([0, 90, 180, 270]):
        x, fs = sf.read(f"out/setup3_{take}/{take}_foa_rot{th:03d}.wav"); W, Y, Z, X = x.T
        f, _, SW = stft(W, fs, nperseg=2048); SX = stft(X, fs, nperseg=2048)[2]; SY = stft(Y, fs, nperseg=2048)[2]
        b = (f > 200) & (f < 4000)
        az = np.arctan2(np.real(np.conj(SW) * SY)[b], np.real(np.conj(SW) * SX)[b]).ravel()
        e = (np.abs(SW) ** 2)[b].ravel()
        h, ed = np.histogram(az, bins=72, range=(-np.pi, np.pi), weights=e)
        h = np.convolve(np.r_[h[-2:], h, h[:2]], np.ones(5) / 5, "valid"); h /= h.max()
        ax = axs[r, c]; ax.set_theta_zero_location("N"); ax.set_theta_direction(1)
        cen = (ed[:-1] + ed[1:]) / 2
        ax.fill(np.r_[cen, cen[0]], np.r_[h, h[0]], color="#c0392b", alpha=.55)
        ax.set_xticks(np.radians([0, 90, 180, 270])); ax.set_xticklabels(["F", "E", "T", "D"])
        ax.set_yticklabels([]); ax.set_title(f"{lab} — {th}°", fontsize=10, pad=12)
fig.suptitle("Direção de chegada da energia (200 Hz–4 kHz) após rotação do campo FOA\n(vista de cima; F = frente, E = esquerda, D = direita, T = trás)", fontsize=10)
fig.tight_layout(h_pad=3); fig.savefig(out, dpi=140)
