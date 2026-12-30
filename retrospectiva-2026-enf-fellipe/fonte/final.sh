#!/bin/bash
# frames + master -> mp4 (1080x1920, 60 fps, two-pass)
cd "$(dirname "$0")"; o=${1:-retrospectiva-2026-enf-fellipe.mp4}; P="-c:v libx264 -preset medium -b:v 5700k -maxrate 13M -bufsize 20M -profile:v high -pix_fmt yuv420p -g 120 -bf 3 -x264-params aq-mode=3:aq-strength=0.9:deblock=-1,-1 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"
I="-framerate 60 -start_number 0 -i out/%05d.jpg"; F="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
ffmpeg -v error -y $I -vf "$F" $P -pass 1 -passlogfile mus/pass -an -f null /dev/null && ffmpeg -v error -y $I -i mus/master.wav -vf "$F" $P -pass 2 -passlogfile mus/pass -c:a aac -b:a 256k -movflags +faststart -shortest "$o" && echo ok > "$o.done"
