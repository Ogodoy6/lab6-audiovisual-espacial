# Lab 6 – Audiovisual Espacial

**UFABC · ESIF001 – Multimídia · Profs. Celso e Minami · Turma noturno**
| Integrante | RA |
|---|---|
| Samuel Batista da Silva | 11202421123 |
| Guilherme Godoy de Genaro | 11202322275 |
| Giovanna Seminatti Olmos | 11202322274 |
| Murilo Fukushima Rodrigues | 11202420717 |
| Samuel Carvalho Tiburcio | 11202420376 |
| Rodrigo Bomfim Carvalho de Almeida | 11202230253 |

Relatório (GitHub Pages): `docs/index.html`, publicado em `https://<usuario>.github.io/<repositorio>/`

## O que foi feito

| Estação | Situação | Produtos |
|---|---|---|
| Setup 1 – estéreo XY | Gravado (3 min 08 s) | XY original, mono, Mid/Side 50 %, XY com ganho equilibrado; análise L−R |
| Setups 3+4 – FOA (Zoom H3-VR, AmbiX) | 2 tomadas: masculina (76 s) e feminina (81 s) | Vídeo sincronizado, FOA rotacionado e binaural em 0/90/180/270°, mapas de direção de chegada |
| Setups 2+5 – Surround 5.1 | Somente vídeo; áudio não gravado (falha do equipamento) | Vídeo da estação |

## Estrutura

```
docs/        página do relatório (GitHub Pages): index.html, fig/, media/ (áudio MP3 e vídeo 360p para web)
scripts/     processamento em Python
  setup1.py      conversão p/ WAV 48k/24, mono, Mid/Side 50 %, versão balanceada, análise L−R por trecho
  foa_doa.py     mapa de direção de chegada pelo vetor intensidade (equivalente ao IEM EnergyVisualizer)
  foa_render.py  rotação yaw do FOA AmbiX + decodificação binaural (17 falantes virtuais, max-rE, HRIR KEMAR/MIT)
  foa_polar.py   diagramas polares das quatro rotações
dados/       (na release) WAV 48 kHz / 24 bits gerados
originais/   (na release) arquivos de aquisição, sem alteração
```

Os arquivos de áudio e vídeo em alta resolução (cerca de 1 GB, com arquivos acima de 100 MB) não cabem no Git comum. Eles estão na **release** `v1.0` deste repositório:

- `lab6-originais.zip`: gravação XY (MP3), WAV AmbiX das duas tomadas, vídeos `00050.MTS` e `fmm.mp4`
- `lab6-dados-setup1.zip`: renderizações XY e `setup1_analise.json`
- `lab6-dados-foa.zip`: FOA rotacionado (4 canais AmbiX) e binaurais das duas tomadas
- vídeo `00009_2.MTS` da estação 5.1 (áudio não gravado)

## Como reproduzir

```bash
pip install numpy scipy soundfile matplotlib
python scripts/setup1.py originais/setup1_xy_original.mp3 dados/setup1 docs/fig
python scripts/foa_doa.py originais/setup3_fem_foa_ambix_audio_cortado.wav docs/fig/foa_fem_doa.png "FOA — tomada feminina"
python scripts/foa_render.py originais/setup3_fem_foa_ambix_audio_cortado.wav dados/setup3_feminina/fem scripts/kemar.npz
```

`kemar.npz` contém as HRIR do KEMAR (MIT, orelha normal). Para gerá-lo, instale o pacote `slab` e salve `slab.HRTF.kemar()` como arrays NumPy (`ir`, `src`, `fs`).

Convenção de ângulos: Ambisonics (azimute positivo para a esquerda, anti-horário visto de cima). Ordem dos canais AmbiX: ACN `W, Y, Z, X`, normalização SN3D.
