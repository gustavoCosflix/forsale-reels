#!/bin/bash
# Carrossel em vídeo 9:16 com trilha: 7 telas de 4s
set -e; cd "$(dirname "$0")"; T=$(mktemp -d); D=25.6
python3 trilha_suave.py $D $T/m.wav
I=(); F=""; for i in 1 2 3 4 5 6 7; do I+=(-loop 1 -framerate 30 -t 4 -i ../posts/carrossel-$i.jpg)
h=1190; [ $i = 7 ] && h=1324; n=$((i-1))
F+="[$n]crop=1080:$h:0:0,pad=1080:1920:0:240:0x120b07,setsar=1,format=yuv420p[v$n];"; done
P=v0; for n in 1 2 3 4 5 6; do F+="[$P][v$n]xfade=transition=slideleft:duration=0.4:offset=$(python3 -c "print(round($n*3.6,1))")[x$n];"; P=x$n; done
ffmpeg -y -loglevel error "${I[@]}" -i $T/m.wav -filter_complex "${F%;}" -map "[x6]" -map 7:a -c:v libx264 -crf 19 -r 30 -af loudnorm=I=-16:TP=-1.5 -ar 44100 -c:a aac -b:a 192k -t $D -movflags +faststart ../posts/carrossel-video.mp4; rm -rf $T
