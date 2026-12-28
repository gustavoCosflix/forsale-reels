cd /tmp/claude-0/s/170987390195/scratchpad/wan
while pgrep -f 'tts.py ref.wav N' >/dev/null; do sleep 3; done
P=env/bin/python; ls ../cb/N7.wav || exit 1
$P enc.py || exit 1
i=0
for k in a1 a2 a3 a4 b1 b2 b3 b4; do
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 ../cb/N$i.wav)
  n=$($P -c "import math;print(min(81,max(53,4*math.ceil(($d+.4)*24*.85/4)+1)))"); echo "CENA $k fala $d quadros $n $(date +%T)"
  $P vae.py enc $k q_$k.png 480 832 && $P gen.py $k x 480 832 $n 1 && $P vae.py dec $k v_$k.mp4 && echo "PRONTA $k $(date +%T)" || echo "ERRO $k"
  i=$((i+1))
done; echo FIM
