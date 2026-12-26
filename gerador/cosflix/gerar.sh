#!/bin/bash
# uso: gerar.sh pasta_das_falas  -> posts/cosflix-anuncio.mp4 (só o quadro "ig"; não há versão fb separada)
set -e; F=$(realpath "$1"); cd "$(dirname "$0")/.."; T=$(mktemp -d); python3 cosflix/audio.py "$F" cosflix/anuncio.wav $T/a.js
cat $T/a.js cosflix/cena.js > roteiro-cosflix.js; node quadros.js cosflix $T
ffmpeg -y -loglevel error -framerate 30 -i $T/ig/%04d.jpg -i cosflix/anuncio.wav -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 19 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af loudnorm=I=-14:TP=-1.5 -ar 44100 -c:a aac -b:a 192k -shortest -movflags +faststart ../posts/cosflix-anuncio.mp4; rm -rf $T
