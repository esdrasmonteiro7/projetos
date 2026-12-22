# Como refazer ou alterar as peças

Rodar tudo de dentro desta pasta `fonte/`. Precisa de Node + Playwright (Chromium), ffmpeg e Python com
`opencv-python-headless numpy scipy mido`; a trilha usa `fluidsynth` + `fluid-soundfont-gm`.

    mkdir -p layers/ov layers/cd inter z audio
    node src/shots.js camadas.json              # textos e camadas (HTML -> PNG transparente)
    python src/overlay.py rodape evento solid loop render       # rodape animado (solid = tela verde, soft = transparente)
    python src/videos.py telao render           # telao | fundo | story | feedv | vinheta_h | vinheta_v | convite | fx_h | fx_v ...
    python src/abertura.py vert solid render    # abertura (vert | wide, solid | soft); semmanj.py gera o cenario das cortinas
    python src/music.py convite vinheta contagem abertura
    node src/timer.js 0 300                     # digitos da contagem

- Textos (data, hora, endereço, frases): `html/rodape.html`, `html/wide.html`, `html/textos.html`, `html/cenas.html`.
- Logos: `layers/logo_*.png` foram recuperados do cartaz em baixa resolução. Troque pelos arquivos oficiais mantendo o nome.
- `clean/extend2/sky/up/crown/title/logos/cut2.py` geraram `layers/` a partir do cartaz original (uso único, com modelos LaMa, BiRefNet e UltraSharp do Hugging Face).

Ensaio geral: variante `ensaio` de `html/rodape.html` e `html/textos.html` (telas em `jobs_en.json`), tudo gerado por `src/fila_en.sh` (`VAR=ensaio` troca os textos da abertura).
