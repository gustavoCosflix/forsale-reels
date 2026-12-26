# Fareja realista (cenas geradas em vídeo)

1. `dog_R0_21.png`: imagem inicial (FLUX klein). É o rosto oficial do Fareja realista.
2. `enc.py`: transforma os textos de `prompts.json` (precisa de `te/` e `tok/`, do Wan-AI/Wan2.2-TI2V-5B-Diffusers).
3. `vae.py enc nome imagem 480 832`, depois `gen.py nome x 480 832 81 semente` (modelo Wan2_2-TI2V-5B-Turbo_fp16, de Kijai/WanVideo_comfy), depois `vae.py dec nome saida.mp4`.
4. Cada cena de 3,4 s leva cerca de 14 minutos em 4 processadores.
5. `roteiro-fareja-real.js`: coloca legenda e avisos sobre os quadros do vídeo.
