#!/bin/bash
# composicao em 4 processos + audio. uso: EXR=fin FONTES=fonts CAM=cam.npy ./final.sh trilha.wav saida.mp4
set -e; D=$(cd "$(dirname "$0")"; pwd); T=${TMP_PARTES:-partes}; mkdir -p "$T"; P=(0 380 850 1325 1800)
for i in 0 1 2 3; do python3 "$D/composicao.py" video ${P[$i]} ${P[$((i+1))]} "$T/$i.mkv" > "$T/$i.log" 2>&1 & done; wait
for i in 0 1 2 3; do echo "file '$i.mkv'"; done > "$T/l.txt"
ffmpeg -y -v error -f concat -safe 0 -i "$T/l.txt" -i "$1" -map 0:v -map 1:a -c:v libx264 -preset slow -crf ${CRF:-17} -maxrate 24M -bufsize 48M -profile:v high -level 4.1 -pix_fmt yuv420p \
  -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -g 30 -af volume=-1.2dB -c:a aac -b:a 320k -ar 48000 -movflags +faststart -t 60 "$2"
