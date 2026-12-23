#!/bin/bash
# uso: montar.sh <pasta com os vídeos originais>   (precisa de opencv-python-headless)
set -e; U=$(realpath "$1"); cd "$(dirname "$0")"; T=$(mktemp -d); mkdir $T/e $T/t; python3 plano.py > plano.js
for f in 25a6 08e2 9867 b6f7 fec9 634b; do (ffmpeg -v error -y -i $U/$f*.mp4 -vf "fps=30,vidstabdetect=shakiness=6:accuracy=12:result=$T/$f.trf" -f null -
ffmpeg -v error -y -i $U/$f*.mp4 -an -vf "fps=30,vidstabtransform=input=$T/$f.trf:smoothing=12:maxshift=22:maxangle=0.05:optzoom=0:zoom=5:interpol=bicubic,hqdn3d=1.5:1.5:3:3" -crf 10 -preset veryfast $T/e/$f.mp4) & done; wait
python3 trilha_som.py $U $T/m.wav; bash render.sh $T/e $T/t $T/m.wav; rm -rf $T
