#!/bin/bash
# uso: render.sh pasta_estab pasta_telas trilha.wav
set -e; E=$1; T=$2; A=$3; cd "$(dirname "$0")"
read N C < <(python3 -c "from plano import *;print(int(FIM*30),int((P+9.58)*30))")
for i in 0 1 2 3; do node telas.js $T ig $((N*i/4)) $((N*(i+1)/4)) & done; wait
node telas.js $T fb $C $((C+(N-C)/2)) & node telas.js $T fb $((C+(N-C)/2)) $N & wait
for i in 0 1 2 3; do python3 imagem.py $E $T ig $((C*i/4)) $((C*(i+1)/4)) $T/p$i.mp4 & done; wait
for v in ig fb; do python3 imagem.py $E $T $v $C $N $T/f$v.mp4 & done; wait
for v in ig fb; do (for i in p0 p1 p2 p3 f$v; do echo "file '$T/$i.mp4'"; done) > $T/$v.txt
ffmpeg -y -v error -f concat -safe 0 -i $T/$v.txt -i $A -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=8 -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart ../../posts/reel-gt8real-$v.mp4; done
