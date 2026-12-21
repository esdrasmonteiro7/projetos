#!/usr/bin/env bash
# Lado a lado: original | réplica (720x1280 cada), áudio do original.
# Uso: render/compare.sh original.mp4 replica.mp4 saida.mp4
set -euo pipefail
ffmpeg -y -hide_banner -loglevel error -i "$1" -i "$2" -filter_complex \
 "[0:v]scale=720:1280,setsar=1,drawtext=text='ORIGINAL':x=20:y=20:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.6[a];\
  [1:v]scale=720:1280,setsar=1,drawtext=text='REPLICA':x=20:y=20:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.6[b];\
  [a][b]hstack=inputs=2[v]" -map "[v]" -map 0:a? -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k -shortest "$3"
echo "ok -> $3"
