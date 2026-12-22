# Versão 2 (visual aprovado): contrato entre os agentes

Visual aprovado pelo usuário: `visual_aprovado_laje.png` (irmãos + laje) no nível de nitidez do teste em 704x1248. Tudo é gerado aqui, em alta qualidade, uma cena por vez.
Roteiro, vozes e tempos (`../roteiro/roteiro.json`, `../audio/tempos.json`, `../audio/cenaNN_mix.wav`) não mudam.

- IMAGENS entrega, por cena: `quadros/cenaNN_tK.png` (704x1248) e, por último, `quadros/cenaNN.json` (sinal de pronto):
  `{"cena":"cena01","trechos":[{"id":"cena01_t1","img":"quadros/cena01_t1.png","inicio":0.0,"fim":2.05,"fala":"c01_f01","prompt":"prompt de movimento em inglês"}]}`
  Trechos cobrem a cena inteira sem buraco; cortes de preferência entre falas. Um trecho com mais de ~2 s precisa de vários blocos de vídeo ou de outro plano: planeje planos variados (geral, médio, close).
- VIDEO entrega: `trechos/cenaNN_tK.mp4`, `cenaNN.mp4` (1080x1920, 24 fps, H.264 + AAC com o mix, duração exata) e `cenaNN_folha.jpg` (folha de contato).

Memória: 15 GB. Só UM modelo carregado por vez. Todo comando que carrega modelo roda sob `flock /tmp/claude-0/s/150881876499/scratchpad/ia/modelo.lock`.
Scripts: `/tmp/claude-0/s/150881876499/scratchpad/ia/{gerar,video,cor,decod_oficial}.py`; Python em `/tmp/claude-0/s/150881876499/scratchpad/venvi/bin/python`, com `HF_HUB_OFFLINE=1`.
Não usar o `taehv` baixado no scratchpad: foi bloqueado pelas permissões. Não contornar bloqueios.
