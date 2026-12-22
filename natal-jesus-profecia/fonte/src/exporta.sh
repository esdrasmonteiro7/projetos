#!/bin/bash
# exporta.sh <horizontal|story> <solid|soft>: gera as versoes "rodape-fica" e "rodape-sai"
cd /tmp/claude-0/s/121271225685/scratchpad; n=$1 m=$2; O=/home/user/projetos/natal-jesus-profecia/8-abertura-do-video; mkdir -p $O/{tela-verde,transparente_iphone,transparente_webm_obs}
B=$(ls $PWD/ffpy/imageio_ffmpeg/binaries/ffmpeg* | head -1); C="-color_primaries bt709 -color_trc bt709 -colorspace bt709"; S="scale=out_color_matrix=bt709:out_range=tv"; SP="setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709"
for v in fica sai; do
 [ $v = fica ] && { sel='lt(n,312)'; af='afade=t=out:st=8.9:d=1.5'; T=10.4; } || { sel='lt(n,276)+gte(n,312)'; af='afade=t=out:st=8.6:d=1.4'; T=10; }
 V="select='$sel',setpts=N/30/TB"; b=${n}_abertura_rodape-$v; I="-i inter/abertura_${n}_$m.mkv -i audio/abertura.wav"
 if [ $m = solid ]; then ffmpeg -y -loglevel error $I -vf "$V,$S,format=yuv420p" -af $af -t $T -r 30 -c:v libx264 -preset medium -crf 15 -g 60 -x264-params aq-mode=3:aq-strength=1.1 -pix_fmt yuv420p $C -c:a aac -b:a 256k -movflags +faststart $O/tela-verde/${b}_tela-verde.mp4
 else $B -y -loglevel error -threads 2 $I -vf "$V,$S,format=yuva420p,$SP" -af $af -t $T -r 30 -c:v libx265 -preset fast -crf 18 -x265-params "log-level=error:alpha=1:pools=2" -tag:v hvc1 $C -c:a aac -b:a 256k -movflags +faststart $O/transparente_iphone/$b.mov
  ffmpeg -y -loglevel error -threads 2 $I -vf "$V,$S,format=yuva420p" -af $af -t $T -r 30 -c:v libvpx-vp9 -crf 24 -b:v 0 -cpu-used 5 -row-mt 1 -auto-alt-ref 0 $C -c:a libopus -b:a 160k $O/transparente_webm_obs/$b.webm; fi
 echo "OK $n $m $v"
done
