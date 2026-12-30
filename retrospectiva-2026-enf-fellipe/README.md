# Retrospectiva 2026, Vereador Enfermeiro Fellipe (Manacapuru)

Código da edição do vídeo vertical (1080x1920, 60 fps, 2 min 2 s), no estilo Apple, em azul-marinho. O vídeo, os quadros, a narração, a trilha e a logo não estão aqui de propósito: este repositório é público.

## Como funciona

A tela é uma página web em que cada quadro depende só do tempo `t`. Um navegador sem janela avança quadro a quadro e salva as imagens. Todos os textos, cortes, movimentos de câmera e efeitos sonoros são presos ao tempo de cada palavra da narração (`fonte/web/words.json`). Se a narração mudar, a edição se ajusta sozinha.

- `fonte/web/main.js`: as cenas, na ordem do roteiro, com molas no lugar de keyframes.
- `fonte/tl.py`: junta as falas, corrige pausas e ritmo, trata a voz e grava `web/words.json`.
- `fonte/sound.py`: trilha original em Ré maior, efeitos por gesto e mixagem em -14 LUFS.
- `fonte/tts/`: narração com voz sintética brasileira. A voz foi desenhada com o Qwen3-TTS (VoiceDesign) e as falas foram geradas com o VoxCPM2. Não é cópia da voz de ninguém.

## Como refazer

Os scripts usam uma pasta de trabalho com os vídeos originais em `raw/`.

1. Narração: `python3 tts/gen.py tts/nar.json` (e `nar2.json`, `nar3.json` para as tomadas extras), `python3 tts/align.py n/*.wav` e `python3 tl.py`.
2. Imagens: `python3 shots.py` (cor, estabilização e 60 quadros por segundo), `python3 smalls.py` (planos do mosaico) e `python3 bake.py w_sau men1 sor1 sor2 agac men2` (desfoque de fundo, com recorte por MODNet e Depth Anything V2) e `python3 smooth.py d_flam d_men d_jan d_bai` (refaz clipes que vieram com quadros repetidos). Depois, `python3 cnt.py`.
3. "Obrigado" escrito à mão: `hwo.py` e `hwo2.py` gravam `web/hw.json`. Logo em camadas: `logo.py`.
4. Trilha: `node shot.mjs cues mus/cues.json` e `REDO=all python3 sound.py`.
5. Render: `node shot.mjs range out 60 0 122 3 0` (e também `3 1` e `3 2`, em paralelo), `python3 scan.py` (procura saltos entre quadros) e `./final.sh`. `./st.sh nome 7 12.5 14 20` monta uma folha de conferência.
6. Capa: `node capa.mjs capa.jpg`.

## Para trocar a narração

Basta trocar os áudios de `n/`, rodar os passos 1, 4 e 5. As cenas se ajustam ao novo tempo.
