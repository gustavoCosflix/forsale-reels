#!/bin/bash
set -e; cd "$(dirname "$0")"; T=$(mktemp -d)
FF=$(command -v ffmpeg || python3 -c "import imageio_ffmpeg as i;print(i.get_ffmpeg_exe())")
node imagens.js & P=$!
faz(){ k=$1; node reels.js ${k}s $T/$k; python3 trilha.py $k $T/$k.wav
"$FF" -y -loglevel error -framerate 30 -i $T/$k/%04d.jpg -i $T/$k.wav -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 19 -colorspace bt709 -c:a aac -b:a 160k -t $k -movflags +faststart ../posts/reel-${k}s.mp4; }
faz 30 & A=$!; faz 7 & B=$!
wait $P; wait $A; wait $B; rm -rf $T
