#!/bin/bash
# junta a pagina com as imagens.  uso: montar.sh <pasta do site>   (site/relogio e site/slides)
cd "$(dirname "$0")"; S=$1; F=${FONTESWEB:-$S/../fontes}
for p in relogio slides; do [ -f web/$p.html ] || continue; mkdir -p $S/$p; cp web/$p.html $S/$p/index.html; cp web/comum.js web/comum.css $S/$p/; cp $F/montserrat.woff2 $F/cinzel.woff2 $S/$p/; echo ok > $S/$p/hora.txt; done
cp web/slides.js $S/slides/; cp $F/newsreader.woff2 $S/slides/; for f in mostrador aceso hora minuto segundo hora-sombra minuto-sombra segundo-sombra filadelfia filadelfia-verde ieadtem; do cp $S/relogio/$f.webp $S/slides/; done; cp $S/relogio/virada.mp4 $S/slides/
