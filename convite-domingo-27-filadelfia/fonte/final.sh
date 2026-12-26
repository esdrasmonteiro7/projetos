#!/bin/bash
# frames + master -> mp4 (60 fps, two-pass)
cd "$(dirname "$0")"; o=${1:-convite-domingo-27-filadelfia.mp4}; P="-c:v libx264 -preset slow -b:v 14M -maxrate 24M -bufsize 32M -profile:v high -pix_fmt yuv420p -g 60 -bf 3 -x264-params aq-mode=3:aq-strength=0.9:deblock=-1,-1 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"
I="-framerate 60 -start_number 0 -i out/%05d.jpg"; F="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
ffmpeg -v error -y $I -vf "$F" $P -pass 1 -passlogfile mus/pass -an -f null /dev/null && ffmpeg -v error -y $I -i mus/master.wav -vf "$F" $P -pass 2 -passlogfile mus/pass -c:a aac -b:a 320k -movflags +faststart -shortest "$o" && echo ok > "$o.done"
