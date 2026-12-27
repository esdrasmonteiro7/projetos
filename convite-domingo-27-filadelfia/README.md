# Convite para o culto de domingo, 27/12/2026 (congregação Filadélfia)

Código da edição do vídeo vertical (1080x1920, 60 fps, 42 s), no estilo Apple. O vídeo, os quadros e a trilha não estão aqui de propósito: este repositório é público.

## Como funciona

A tela é uma página web em que cada quadro depende só do tempo `t`. Um navegador sem janela avança quadro a quadro e salva as imagens.

- `fonte/web/main.js`: a linha do tempo inteira, com molas no lugar de keyframes. Os textos e os tempos de cada palavra ficam no começo do arquivo.
- `fonte/web/style.css`: tipografia, vidro e cartões.
- `fonte/sound.py`: trilha original em Mi maior, o trecho do hino, as falas, os efeitos e a mixagem.

## Como refazer

Os scripts usam uma pasta de trabalho fixa (variável `B`) com o vídeo do pastor e os planos já corrigidos pelo projeto `natal-jesus-profecia-video`, na raiz deste repositório.

1. Vídeo do pastor: extrair os quadros de 5,9 s a 27,5 s (`ffmpeg -ss 5.9 -t 21.6 -i video.mp4 -vf "fps=30,hqdn3d=1.5:1.2:3:3,scale=1080:1920:flags=lanczos,unsharp=5:5:0.55:5:5:0" src/p/%05d.jpg`) e rodar `matte.py` (MODNet), `depth.py` (Depth Anything V2) e `cut.py`. O resultado é o recorte limpo e o fundo desfocado.
2. Imagens de apoio: `prepq.py` corrige os planos da pregação e `br.py` gera os tamanhos usados nos cartões.
3. "Feliz Natal" escrito à mão: `hw.py` e `hw2.py` tiram o traço da fonte Sacramento e gravam `web/hw.json`.
4. Voz: `dfn.py` reduz o ruído (DeepFilterNet3). Depois, `sound.py` gera `mus/master.wav`.
5. Render: `node shot.mjs range out 60 0 42 3 0` (e também `3 1` e `3 2`, em paralelo) e `final.sh`. `node shot.mjs still pasta 12.5` gera um quadro só, para conferir.
6. Capa: `node capa.mjs 00073 capa.jpg`, com o número do quadro do pastor.

## Versão "É hoje" (20 s)

Corte curto para o próprio domingo. Reaproveita as cenas do convite (`web/main20.js`), com abertura, montagem do Natal e tela final novas.

1. Trilha: `python3 sound20.py` (grava em `mus20/`).
2. Quadros: `PAGE=index20.html node shot.mjs range out20 60 0 20 1 0`.
3. Vídeo: `./final20.sh`.
4. Capa: `node capa20.mjs 00073 capa.jpg`.
