# Papo Reto com Tororó

Edição vertical (1080x1920, 60 fps, 87,8 s) e vinheta avulsa (8 s), feitas por código.
Episódio 2 (trajetória, 62,6 s) em `ep2/`.
Mídia, áudio e PNGs ficam fora do repositório, que é público.

## Estrutura
- `stage/vin.js`: vinheta. t=0 cai em 7,20 s da música; batidas de 0,3 s e "drop" em t=2,1.
- `stage/body.js`: corpo. Modos F (tela cheia), C (cartão) e G (gráfico em tela cheia), ilha dinâmica, painéis, legendas.
- `stage/index.html`: `seek(t)` desenha qualquer instante. `?solo` = vinheta avulsa.
- `work/edl.py`: cortes de pausa. `work/caps.py`: texto e tempo das legendas. `work/mix.py`: voz, música e efeitos.
- `work/render.js i n main|solo`: quadros, dividido em n processos.

## Refazer
1. Em `an/`: `fala.mp4`, `musica.mp4` (e os `.wav` 48 kHz), `logo.png`, `cabeca.png`. Fonte Inter Display em `stage/a/`, ícones do pacote npm `@iconify-json/fluent-emoji` (MIT) em `npm/svg`.
2. De dentro de `work/`: `icons.js`, `pieces.py`, `asr.py`, `face.py`, `edl.py`, `caps.py`, `mix.py`, `solo.py`.
3. Quadros da fala em `stage/f/%05d.jpg` (30 fps, 1080x1920); servir `stage/` na porta 8123; rodar `render.js`.
4. Vinheta e encerramento são gravados com 4 subquadros por quadro e somados (desfoque de movimento).

Para um novo episódio: trocar a fala, refazer `asr`/`edl`/`caps` e escrever as cenas em `buildScenes()`. A vinheta não muda.
A música termina em 97,4 s; depois disso o arquivo original tem o som do logo do TikTok.

## Episódio 2 (`ep2/`)
- Usa `lib.js`, `vin.js` e `stage/a/` do episódio 1 (copiar para `ep2/stage/`). Só o corpo é novo.
- `stage/cenas.js`: cenas do episódio (`buildScenes()`), em tempo de saída. `stage/body.js`: motor (modos em `MODES`, zooms em `ZP`).
- Quadros 0-344 e os 246 do encerramento são os do episódio 1: a música é a mesma nesses trechos. `render.js` faz só 345-3509.
- Ordem: `asr.py`, `face.py` + `facefix.py`, `lev.py` + `edl.py`, `caps.py`, `mix.py`, `render.js`, `avg.py`.
- Emenda da música em 35,1 s (volta 8,4 s) para o "drop" cair no encerramento, em 58,5 s.
