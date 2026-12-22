cd /tmp/claude-0/s/121271225685/scratchpad; export VAR=ensaio; P=./venv/bin/python; O=/home/user/projetos/natal-jesus-profecia/9-ensaio-geral-hoje; mkdir -p $O/{tela-verde,transparente_iphone}
B=$(ls $PWD/ffpy/imageio_ffmpeg/binaries/ffmpeg* | head -1); C="-color_primaries bt709 -color_trc bt709 -colorspace bt709"; S="scale=out_color_matrix=bt709:out_range=tv"; SP="setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709"
ex(){ m=$1; for v in fica sai; do
 [ $v = fica ] && { sel='lt(n,312)'; af='afade=t=out:st=8.9:d=1.5'; T=10.4; } || { sel='lt(n,276)+gte(n,312)'; af='afade=t=out:st=8.6:d=1.4'; T=10; }
 V="select='$sel',setpts=N/30/TB,$S"; I="-i inter/ensaio_abertura_story_$m.mkv -i audio/abertura.wav"; b=story_ensaio_abertura_rodape-$v
 if [ $m = solid ]; then ffmpeg -y -loglevel error $I -vf "$V,format=yuv420p" -af $af -t $T -r 30 -c:v libx264 -preset medium -crf 15 -g 60 -x264-params aq-mode=3:aq-strength=1.1 $C -c:a aac -b:a 256k -movflags +faststart $O/tela-verde/${b}_tela-verde.mp4
 else $B -y -loglevel error -threads 2 $I -vf "$V,format=yuva420p,$SP" -af $af -t $T -r 30 -c:v libx265 -preset fast -crf 18 -x265-params "log-level=error:alpha=1:pools=2" -tag:v hvc1 $C -c:a aac -b:a 256k -movflags +faststart $O/transparente_iphone/$b.mov; fi && echo "OK $m $v" || echo "FALHOU $m $v"; done; }
$P src/abertura.py vert solid render && echo OK render solid || echo FALHOU solid
ex solid & $P src/overlay.py rodape ensaio solid loop render && cp inter/story_ensaio_loop_verde.mp4 $O/tela-verde/story_ensaio_rodape_loop_tela-verde.mp4 && echo OK loop verde || echo FALHOU loop verde
$P src/videos.py story_ensaio && cp inter/story_ensaio.mp4 $O/story_ensaio-geral-hoje_animado.mp4 && echo OK story animado || echo FALHOU story
$P src/abertura.py vert soft render && echo OK render soft || echo FALHOU soft
ex soft & $P src/overlay.py rodape ensaio soft loop render && bash hevc.sh inter/story_ensaio_loop_alpha.mkv $O/transparente_iphone/story_ensaio_rodape_loop.mov && echo OK loop alpha || echo FALHOU loop alpha
wait; echo FIM
