# Mono Motion

Motor de motion graphics em código (HTML → MP4) para o nosso estilo de edição padrão:
monocromático, tipografia cinética com letras subindo do desfoque, objetos 3D cromados, UI de vidro,
transições por zoom/íris. As regras do estilo estão em **[GUIA_DE_ESTILO.md](GUIA_DE_ESTILO.md)**.

## Estrutura

```
engine/      time.js (tempo/easing), stage.js (palco), depth.js (camadas em profundidade), components.js (texto, vidro, cursor, onda...),
             objects3d.js (lente, iPhone, Mac, moeda, tecla Skill, caixa de som), styles.css (tokens)
render/      render.mjs (MP4), still.mjs (fotos de tempos específicos), compare.sh (lado a lado)
projects/    replica/ (refação do vídeo de referência), _modelo/ (ponto de partida), _smoke/ (teste),
             vieira_logo/ (animação da logo), vieira_rodape/ (rodapé de stories "lavagem concluída")
tools/       transcribe.py (narração → palavras com tempo)
assets/      fontes (Inter Display, JetBrains Mono, Kaushan Script; todas OFL) e marcas/ (logos vetorizadas)
ref/         mídia de referência e narrações (fora do git)
```

## Uso

```bash
npm install                                   # three.js
npm test                                      # testes do núcleo de tempo

# prévia: sirva a pasta e abra projects/<nome>/index.html (barra de play + ?t=12.5 abre no tempo)
npx http-server . -p 8080

# fotos de conferência
node render/still.mjs projects/replica 1.4 33.8 --out out/stills

# vídeo final (1080x1920, 30 fps) com a narração
node render/render.mjs projects/replica --out out/replica.mp4 --audio ref/narracao_original.m4a --workers 4

# sobreposição com transparência (.mov) e com fundo verde para chroma key (.mp4)
node render/render.mjs projects/vieira_rodape --alpha --query bg=transparent --out out/rodape.mov
node render/render.mjs projects/vieira_rodape --query bg=green --out out/rodape_verde.mp4

# 60 fps com desfoque de movimento (2 subquadros por quadro)
node render/render.mjs projects/vieira_concluida_camadas --fps 60 --mblur 2 --out out/camadas.mp4

# efeitos sonoros sintetizados (whoosh, pop, brilho, ding)
tools/sfx.sh out/sfx

# comparar com a referência
render/compare.sh ref/original.mp4 out/replica.mp4 out/comparacao.mp4
```

O renderizador usa o Chromium do Playwright (WebGL por SwiftShader). Cada cena é função pura do tempo:
renderizar um quadro isolado dá o mesmo resultado que renderizar a sequência.

## Criar um vídeo novo

1. Narração em `ref/` → `python3 tools/transcribe.py ref/narracao.m4a ref/narracao.json` (tempos por palavra).
2. Copie `projects/_modelo` para `projects/<nome>`, ajuste `duration`, `audio` e o `lightTrack`.
3. Uma cena por ideia (0,8–1,5 s), com o texto entrando 0,1–0,3 s antes da palavra falada.
4. Confira com `still.mjs` e renderize com `render.mjs --audio`.

A réplica (`projects/replica`) é material de estudo: a narração e o conteúdo são do autor original e não vão para o git.
