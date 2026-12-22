#!/bin/bash
# alpha: HEVC com alpha (iPhone/CapCut) + WebM (OBS) + ProRes 4444 (so entrada-saida e titulo)
cd /tmp/claude-0/s/121271225685/scratchpad; f=$1; b=$(basename $f _alpha.mkv); b=${b%.mkv}; O=/home/user/projetos/natal-jesus-profecia/${2:-2-rodapes-animados}
B=$(ls $PWD/ffpy/imageio_ffmpeg/binaries/ffmpeg* | head -1); mkdir -p $O/transparente_{iphone,mov_prores,webm_obs}
C="-color_primaries bt709 -color_trc bt709 -colorspace bt709"; S="scale=out_color_matrix=bt709:out_range=tv"
[ -s $O/transparente_iphone/$b.mov ] || $B -y -loglevel error -threads 2 -i $f -vf "$S,format=yuva420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709" -c:v libx265 -preset fast -crf 17 -x265-params "log-level=error:alpha=1:pools=2" -tag:v hvc1 $C -movflags +faststart $O/transparente_iphone/$b.mov
case $b in *entrada-saida*|titulo*) ffmpeg -y -loglevel error -threads 2 -i $f -vf "$S,format=yuva444p10le" -c:v prores_ks -profile:v 4444 -qscale:v 30 -alpha_bits 8 -vendor apl0 $C $O/transparente_mov_prores/$b.mov;; esac
[ "$3" = sowebm0 ] || ffmpeg -y -loglevel error -threads 2 -i $f -vf "$S,format=yuva420p" -c:v libvpx-vp9 -crf 26 -b:v 0 -cpu-used 5 -row-mt 1 -auto-alt-ref 0 $C $O/transparente_webm_obs/$b.webm
echo "OK alpha $b"
