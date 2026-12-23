#!/bin/bash
# uso: reel.sh <checagens|desconto>  (gera versão Instagram e versão Facebook)
set -e; N=${1:?roteiro}; cd "$(dirname "$0")"; T=$(mktemp -d)
node quadros.js $N $T; python3 trilha_suave.py $(cat $T/dur) $T/m.wav
for v in ig fb; do ffmpeg -y -loglevel error -framerate 30 -i $T/$v/%04d.jpg -i $T/m.wav -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 20 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af loudnorm=I=-14:TP=-1.5 -ar 44100 -c:a aac -b:a 192k -shortest -movflags +faststart ../posts/reel-$N-$v.mp4 & done; wait; rm -rf $T
