"""Setup 1 (XY): conversão, versões mono e Mid/Side reduzida, análise por trecho."""
import json, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

src, out, fig_dir = sys.argv[1], sys.argv[2], sys.argv[3]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "f32le", "-acodec", "pcm_f32le", "-"],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
x = resample_poly(x, 160, 147, axis=0)  # 44.1k -> 48k
fs = 48000
L, R = x[:, 0], x[:, 1]
M, S = (L + R) / 2, (L - R) / 2

def w(name, y):
    sf.write(f"{out}/{name}", y, fs, subtype="PCM_24")

w("setup1_xy_original.wav", x)
w("setup1_xy_mono.wav", np.column_stack([M, M]))
k = 0.5  # largura reduzida: Side atenuado 6 dB
w("setup1_xy_ms_largura50.wav", np.column_stack([M + k * S, M - k * S]))
# versão com ganho corrigido: L1 (centro) aparece +3,3 dB à esquerda -> atenua L em 3,3 dB
g = 10 ** (-3.3 / 20)
w("setup1_xy_balanceado.wav", np.column_stack([g * L, R]))

def db(v): return 10 * np.log10(v + 1e-20)
# trechos identificados na gravação (agrupamento da diferença de nível L-R);
# a tomada não seguiu exatamente os tempos do storyboard
segs = [(0, 23, "L1 centro: abertura"), (23, 58, "L2 esquerda: solução A"), (58, 64, "L1 transição"),
        (64, 136, "L3 direita + diálogo"), (136, len(L) / fs, "Síntese e conclusão (L1)")]
res = []
for a, b, lab in segs:
    l, r = L[int(a * fs):int(b * fs)], R[int(a * fs):int(b * fs)]
    m, s = (l + r) / 2, (l - r) / 2
    res.append(dict(trecho=lab, ini=a, fim=round(b, 1),
                    ild_db=round(db(np.mean(l**2)) - db(np.mean(r**2)), 1),
                    corr=round(float(np.corrcoef(l, r)[0, 1]), 2),
                    side_mid_db=round(db(np.mean(s**2)) - db(np.mean(m**2)), 1)))
tot = dict(pico_L=round(20*np.log10(np.abs(L).max()), 1), pico_R=round(20*np.log10(np.abs(R).max()), 1),
           corr=round(float(np.corrcoef(L, R)[0, 1]), 2), dur=round(len(L)/fs, 1),
           perda_mono_db=round(db(np.mean(M**2)) - db((np.mean(L**2)+np.mean(R**2))/2), 1))
json.dump(dict(trechos=res, total=tot), open(f"{out}/setup1_analise.json", "w"), ensure_ascii=False, indent=1)

# gráfico: diferença de nível L-R em janelas de 0,5 s com voz ativa
win = fs // 2
n = len(L) // win
t, ild = [], []
for i in range(n):
    l, r = L[i*win:(i+1)*win], R[i*win:(i+1)*win]
    e = np.mean(l**2) + np.mean(r**2)
    if db(e) > -55:
        t.append((i + .5) * win / fs); ild.append(db(np.mean(l**2)) - db(np.mean(r**2)))
fig, ax = plt.subplots(figsize=(10, 3.6))
cols = ["#e3e3e3", "#cfe3f7", "#e3e3e3", "#f7d9cf", "#e3e3e3"]
for (a, b, lab), c in zip(segs, cols):
    ax.axvspan(a, b, color=c, alpha=.6, lw=0)
    ax.text((a + b) / 2, 11.6, lab.split(":")[0], ha="center", va="top", fontsize=7.5)
ax.scatter(t, ild, s=7, color="#1f4e79")
ax.axhline(0, color="k", lw=.6)
ax.set_ylim(-8, 12)
for yv, nm in [(8.9, "L2"), (3.3, "L1"), (-0.7, "L3")]:
    ax.axhline(yv, color="#888", lw=.6, ls="--"); ax.text(len(L)/fs+1, yv, nm, va="center", fontsize=8); ax.set_xlim(0, len(L)/fs)
ax.set_xlabel("tempo (s)"); ax.set_ylabel("L − R (dB)\n+ = esquerda")
ax.set_title("Setup 1 — diferença de nível entre canais (janelas de 0,5 s com voz)")
fig.tight_layout(); fig.savefig(f"{fig_dir}/setup1_ild.png", dpi=150)
print(json.dumps(dict(trechos=res, total=tot), ensure_ascii=False, indent=1))
