#!/bin/bash
# rodar.sh cenaNN: espera o JSON da cena, depois difunde e decodifica sob o lock de memória (retomável)
cd "$(dirname "$0")"; C=$1; PY=../../venvi/bin/python; L=../modelo.lock
export HF_HUB_OFFLINE=1 MALLOC_CONF=thp:always,dirty_decay_ms:-1,muzzy_decay_ms:-1 LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libjemalloc.so.2
until [ -s /home/user/forsale-reels/capitulo-01/v2/quadros/$C.json ]; do sleep 5; done; sleep 2
mem(){ until [ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -gt $1 ]; do sleep 5; done; }; export -f mem
flock $L bash -c "mem 12000; $PY difundir.py $C && mem 6000 && $PY decodificar.py $C"; echo "fim $C codigo $?"
