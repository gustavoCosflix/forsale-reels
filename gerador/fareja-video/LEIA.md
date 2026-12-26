# Fareja com movimento de verdade

O visual é o do Fareja original (`gerador/fareja/`). O cachorro fotorrealista foi testado e descartado pelo usuário em 26/12.

1. Voz: `tts.py` (Chatterbox multilíngue, licença MIT), com a voz antiga do Fareja como referência.
2. Movimento: `enc.py` (textos de `prompts.json`), `vae.py enc cena imagem 480 832`, `gen.py cena x 480 832 81 1`, `vae.py dec`. Modelo Wan2_2-TI2V-5B-Turbo_fp16 (Kijai/WanVideo_comfy) e `vae`, `te`, `tok` de Wan-AI/Wan2.2-TI2V-5B-Diffusers.
3. Boca no tempo da voz: `junta.py` e `junta2.py` seguem a boca quadro a quadro e abrem a mandíbula pelo volume da fala.
4. Acabamento: `encv.py comp.npy nome 480`, `gen.py nome x 480 832 53 5 0.78`, `vae.py dec nome saida.mp4`. Mistura a boca ao vídeo sem perder o ritmo.
5. Montagem: `monta.py` e `roteiro-fareja-novo.js`.

Conferir sempre: estampas ou objetos que aparecem do nada no fim da cena (cenas curtas, de 2 s, erram menos).
