# Convite para o Culto da Virada, 31/12/2026 (congregação Filadélfia)

Código da edição do vídeo vertical (1080x1920, 60 fps, 44 s), no estilo Apple. O vídeo, os quadros, as fotos da igreja, o logo e a trilha não estão aqui de propósito: este repositório é público.

## Como funciona

A tela é uma página web em que cada quadro depende só do tempo `t`. Um navegador sem janela avança quadro a quadro e salva as imagens.

- `fonte/web/main.js`: a linha do tempo inteira. As deixas são as palavras do pastor, em segundos do vídeo original; `o()` converte para o tempo do filme, já sem as pausas longas (`SEG`).
- `fonte/web/style.css`: tipografia, vidro e cartões.
- `fonte/sound.py`: trilha original em Ré maior, efeitos, voz e mixagem.

Cenas: notificação → pastor → lembretes → "especial" → roda de datas → 21:30 com a igreja dentro dos números → templo → cadeira vazia → famílias → "Culto da Virada" → relógio passando da meia-noite → oração e louvor → mosaico que vira coração e depois casa → "Vem pra cá!" → 2027 enchendo de ouro → tela final.

## Como refazer

Os scripts usam uma pasta de trabalho fixa com o vídeo do pastor, os vídeos da igreja e as ferramentas de cor do projeto `natal-jesus-profecia-video`, na raiz deste repositório.

1. Pastor: extrair os quadros do vídeo em `src/p` e rodar `pj.sh`. Ele chama `md.py` (recorte com MODNet e profundidade), `cut.py` (borda limpa) e `c60.py` (quadros intermediários para 60 fps). Depois, `gap.py 0 1` tira o último resto da árvore entre a manga e o paletó (grava em `web/c2`, que substitui `web/c`). `gapt.py ok` compara com o recorte anterior (`web/c_antes`) e devolve os furos que durariam menos de 16 quadros, para nada piscar. `bgp.py` cria os fundos: a árvore de Natal que aparecia atrás dele não entra no vídeo.
2. Igreja: `brq.py` corrige a cor, estabiliza a câmera e gera 60 fps. `tiles.py` monta o mosaico e `track.py` segue a cadeira vazia. Só entram imagens da igreja, sem a peça de Natal.
3. Voz: `dfn.py` reduz o ruído (DeepFilterNet3). Depois, `sound.py` gera `mus/master.wav`.
4. Render: `node shot.mjs range out 60 0 43.9 4 0` (e também `4 1`, `4 2` e `4 3`, em paralelo), `python3 scan.py 2634` para conferir e `final.sh` para fechar o vídeo.
5. Capa: `node capa.mjs capa.jpg`. O quadro do pastor vem da variável `PF` (padrão `00046`).
