# Virada 2027: contagem para o telão da Congregação Filadélfia

Vídeo de 60 s, 1920x1080, 30 fps. **Dê play às 23:59:50**: a meia-noite cai exatamente em 10,000 s.

Conceito: "A Porta Aberta" (Apocalipse 3.8, a carta à igreja em Filadélfia). O mostrador do relógio é uma porta de duas folhas. A cada segundo o ponteiro salta e o número gira; no 3, 2, 1 a porta racha em luz; à meia-noite os ponteiros se alinham no XII, a porta abre e a câmera atravessa até o 2027.

| tempo | tela |
|---|---|
| 0 a 10 s | contagem 10 a 1, relógio 3D |
| 10 s | porta abre, 2027 |
| 16 s | Que Deus abençoe 2027 |
| 22 s | Filadélfia, congregação abençoada por Deus |
| 28 s | Apocalipse 3.8 |
| 38 a 60 s | 2027, Feliz Ano Novo, Filadélfia |

## Como refazer

Precisa de `pip install bpy==5.3.1 OpenEXR opencv-python-headless scipy fonttools brotli shapely pillow` e das fontes Archivo, Cinzel e Newsreader (Fontsource).

1. `fontes.py`: gera os TTF usados em `fonts/`.
2. `relogio3d.py fin 0 299 1 1600 4`, `relogio3d.py fin 300 587 1 1600 8`: render 3D (Cycles, EXR com alfa).
3. `camera.py cam.npy`: exporta a câmera para as partículas.
4. `trilha.py trilha.wav`: música e efeitos, sintetizados do zero (sem direitos autorais de terceiros).
5. `final.sh`: composição em 4 partes e arquivo final. `composicao.py quadro 440 teste.png` gera um quadro só.

Textos: `TXT`, em `composicao.py`. Gravação no aro do relógio: `GRAV`, em `relogio3d.py`.
