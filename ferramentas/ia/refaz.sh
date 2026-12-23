#!/bin/bash
# refaz.sh: refaz trechos (semente 2, prompt novo), um por vez, só com a máquina ociosa: parte 4 pronta e ninguém usando ou esperando o lock
cd "$(dirname "$0")"; PY=../../venvi/bin/python; T=/home/user/forsale-reels/capitulo-01/v2/trechos; mkdir -p v1
export HF_HUB_OFFLINE=1 LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libjemalloc.so.2
ocioso(){ ! pgrep -x flock >/dev/null; }
for id in cena04_t4 cena02_t4 cena01_t5 cena01_t1; do
 until ocioso ; do sleep 45; done
 cp -n $T/$id.mp4 v1/
 $PY - $id <<'P'
import json,sys,os
i=sys.argv[1]; q=json.load(open('prompts.json')); q.update(json.load(open('refazer_prompts.json'))); json.dump(q,open('prompts.json','w'))
s=json.load(open('sementes.json')) if os.path.exists('sementes.json') else {}; s[i]=2; json.dump(s,open('sementes.json','w'))
P
 flock ../modelo.lock bash -c "MALLOC_CONF=thp:always,dirty_decay_ms:-1,muzzy_decay_ms:-1 $PY difundir.py ${id%_*} $id && MALLOC_CONF=thp:always,dirty_decay_ms:3000,muzzy_decay_ms:3000 $PY decodificar.py ${id%_*} $id"; sleep 60; echo "REFEITO $id"
done
