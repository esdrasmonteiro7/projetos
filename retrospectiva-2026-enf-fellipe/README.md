# Retrospectiva 2026, Vereador Enfermeiro Fellipe (Manacapuru)

Código da edição do vídeo vertical (1080x1920, 60 fps, 1 min 57 s), no estilo Apple, em azul-marinho. O vídeo, os quadros, a narração, a trilha e a logo não estão aqui de propósito: este repositório é público.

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
5. Render: `node shot.mjs range out 60 0 122 3 0` (e também `3 1` e `3 2`, em paralelo), `python3 need.py` (confere se todos os clipes existem), `python3 scan.py` (procura saltos entre quadros e reprova se achar um corte indevido) e `./final.sh`. `./st.sh nome 7 12.5 14 20` monta uma folha de conferência.
6. Capa: `node capa.mjs capa.jpg`.

## Câmera travada na tribuna

O clipe da tribuna foi gravado na mão. A trava usa só o fundo (parede e bancada), nunca a pessoa:

1. `python3 lock.py` acha o movimento da câmera pela bancada; `python3 nv/wall.py` mede a parede, que se move diferente por estar mais longe.
2. `python3 nv/refine.py` refina os dois planos por pontos fixos (câmera de segurança, quina do teto, ripas).
3. `python3 nv/apply.py saida primeiro ultimo x0 y0 zoom` gera o clipe a partir do 4K. Usados: `web/n/trib 0 272 88 80 1.185` (painel) e `web/n/trib2 157 314 112 80 1.12` (abertura).
4. `python3 nv/res2.py` confere o resultado.

`node shot.mjs ov` procura textos sobrepostos e `node shot.mjs edge`, textos colados na borda.

## Para trocar a narração

Com um arquivo único de narração (a versão 2 usa uma voz gerada pelo cliente no ElevenLabs):

1. `python3 tts/split.py` dá o tempo aproximado de cada palavra. Com ele, corte o áudio em 12 falas (`tts/e/n1a_1.wav`, `n1b_1.wav`...), sempre no meio de uma pausa.
2. `python3 align.py e/*.wav`, dentro de `tts/`, alinha palavra por palavra.
3. `NARR=tts/e TEMPO=1.0 python3 tl.py` monta a voz e grava `web/words.json`. `PACE`, em `tl.py`, acrescenta respiros quando uma frase sai rápida demais para as imagens.
4. Repita os passos 4 e 5 acima. Em `scan.py`, passe o número de quadros (`python3 scan.py 7051`).

As cenas, os textos, a trilha e os efeitos se ajustam sozinhos ao novo tempo.
