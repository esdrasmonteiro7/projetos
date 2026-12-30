# Convite para o podcast (vídeo vertical, 25,4 s)

Código da edição: 1080x1920, 60 fps, estilo Apple. O vídeo, a capa, os quadros, a logo e a voz não estão aqui de propósito, porque este repositório é público.

## Como funciona

A tela é uma página web em que cada quadro depende só do tempo `t`. Um navegador sem janela avança quadro a quadro e salva as imagens.

- `fonte/web/main.js`: a linha do tempo inteira. Os textos e o segundo de cada palavra ficam na lista `T`.
- `fonte/web/style.css`: tipografia, degradês e vidro.
- `fonte/sound.py`: trilha original (105 BPM, ré maior), voz e efeitos.

## Como refazer

Rodar tudo dentro de uma pasta de trabalho com os arquivos de `fonte/`.

1. Quadros do clipe: 30 fps em `src/f` (original) e `src/d` (com `hqdn3d=1.4:1.2:3.5:3.5`). Vinheta em 1080x1920, 60 fps, em `web/o`.
2. `rvm.py` recorta a pessoa (Robust Video Matting, em `dl/rvm_gh.onnx`), `grade.py 0 1` corrige a cor, `paper.py 0 1` tira a folha solta da mesa e `track.py` acompanha o rosto e mede a voz.
3. Voz: áudio do clipe em `v48.wav` (mono, 48 kHz); `dfn.enhance(x, sr, atten=24)` gera `v48c.wav`. Depois, `sound.py` gera `mus/master.wav`.
4. Fontes em `web/fonts`: Inter Display e Newsreader Italic. Logo em `web/img/logo.png` e só o retrato em `web/img/avatar.png`.
5. `node shot.mjs range out 60 0 25.4 1 0` gera os quadros; `node shot.mjs still pasta 12.5` gera um só, para conferir. Capa: `node capa.mjs 00550 capa.jpg`.

`web/gap.json` guarda o vão branco da abertura da vinheta, onde o vídeo continua aparecendo enquanto os painéis fecham.
