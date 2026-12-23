#!/bin/bash
# adiante.sh cenaNN: difunde e decodifica a cena inteira (retomável), num lock só
cd "$(dirname "$0")"; C=$1
[ -z "$TRAVA" ] && TRAVA=1 exec flock ../modelo.lock "$0" $C
export HF_HUB_OFFLINE=1 LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libjemalloc.so.2; PY=../../venvi/bin/python
until [ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -gt 12000 ]; do sleep 3; done
MALLOC_CONF=thp:always,dirty_decay_ms:-1,muzzy_decay_ms:-1 $PY difundir.py $C && MALLOC_CONF=thp:always,dirty_decay_ms:3000,muzzy_decay_ms:3000 $PY decodificar.py $C; echo "FIM adiante $C $?"
