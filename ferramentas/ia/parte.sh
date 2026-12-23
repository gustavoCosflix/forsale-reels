#!/bin/bash
# parte.sh N: espera as imagens, difunde e decodifica só os trechos da parte N e monta v2/parteNN.mp4 (retomável)
cd "$(dirname "$0")"; PY=../../venvi/bin/python; N=$1
if [ -z "$TRAVA" ]; then until $PY ids.py $N >/dev/null 2>&1; do sleep 10; done; TRAVA=1 exec flock ../modelo.lock "$0" $N; fi
export HF_HUB_OFFLINE=1 LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libjemalloc.so.2
DE=thp:always,dirty_decay_ms:3000,muzzy_decay_ms:3000; DI=thp:always,dirty_decay_ms:-1,muzzy_decay_ms:-1
until [ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -gt 12000 ]; do sleep 3; done
$PY ids.py $N | awk '{a[$1]=a[$1]" "$2} END{for(c in a) print c a[c]}' | sort > ids$N.txt; cat ids$N.txt
while read l; do MALLOC_CONF=$DI $PY difundir.py $l </dev/null || exit 1; done < ids$N.txt
while read l; do MALLOC_CONF=$DE $PY decodificar.py $l </dev/null || exit 1; done < ids$N.txt
sleep 50; $PY partes.py $N; echo "FIM parte $N codigo $?"
