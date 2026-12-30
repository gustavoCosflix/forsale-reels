# retomável: pula o que já existe
cd /tmp/claude-0/s/170987390195/scratchpad/wan; P=env/bin/python
ls e_f4.pt >/dev/null 2>&1 || $P enccf.py || exit 1
for k in "$@"; do [ -s v_$k.mp4 ] && continue
  [ -s l_$k.pt ] || { $P vae.py enc $k q_$k.png 480 832 && $P gen.py $k x 480 832 81 1; } || { echo ERRO $k; continue; }
  $P vae.py dec $k v_$k.mp4 && echo "PRONTA $k $(date +%T)" || echo "ERRO $k"
done; echo FIM
