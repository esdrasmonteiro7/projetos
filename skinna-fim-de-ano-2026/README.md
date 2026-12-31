# Skinna: vídeo de fim de ano 2026

Código da edição do vídeo institucional vertical (1080x1920, 60 fps, 60 s). O vídeo, os quadros, as fotos, o logo, a narração e a trilha não estão aqui de propósito: este repositório é público.

## Como funciona

A tela é uma página web em que cada quadro depende só do tempo `t`. Um navegador sem janela avança quadro a quadro e salva as imagens.

- `fonte/web/main.js`: a linha do tempo inteira, com as deixas presas às palavras da narração.
- `fonte/web/style.css`: tipografia e cartões.
- `fonte/edl_sk.py`: lista de planos (clipe, início, duração, velocidade, enquadramento) e ajustes de cor por clipe.
- `fonte/voz.json`: montagem da narração (parte, início, fim, posição no filme), já sem pausas mortas nem a frase repetida.
- `fonte/sound.py`: trilha original (piano, cordas e percussão, de Fá maior para Sol maior na virada), efeitos, voz e mixagem.

Cenas: faíscas e fachada acendendo → chapa, tempero, capricho e carinho → "Cada detalhe. Cada pedido. Cada momento." → pausa e virada do lanche para os clientes em "E FOI POR SUA CAUSA." → sorriso, encontro e comemoração → cliente, amigo, parceiro e colaborador → mural que vira "nós." → 2026 virando 2027 → "QUE VENHA 2027!" → "FELIZ ANO NOVO!" → assinatura com o logo.

## Como refazer

Os scripts usam uma pasta de trabalho com as pastas `raw/` (vídeos, fotos, logo e narração originais) e `nv/` (narração sem ruído), além das ferramentas dos projetos `natal-jesus-profecia-video` e `convite-virada-2027-filadelfia`, na raiz deste repositório.

1. Voz: `dfn.py` (do projeto `convite-virada-2027-filadelfia`) reduz o ruído da narração.
2. Imagem: `prep_sk.py` corrige a cor, firma a câmera e gera a câmera lenta em 60 fps. `fotos.py` trata as fotos e separa o logo. `tiles.py` monta o mural.
3. Som: `python3 sound.py` gera `mus/master.wav` em -14 LUFS.
4. Render: `render.sh`, depois `python3 scan.py 3600` para conferir e `final.sh` para fechar o vídeo. Os saltos em 1,0 s e 1,1 s são a lâmpada da fachada dando partida.
5. Capa: `PAGE=capa.html node shot.mjs still st/capa 0`.
