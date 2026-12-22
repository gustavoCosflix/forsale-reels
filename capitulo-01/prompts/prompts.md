# Prompts do capítulo 1: O Mais Forte do Morro

Use este arquivo para recriar as cenas num gerador de vídeo por IA (Veo, Kling e similares). A parte visual está em inglês, que esses geradores costumam entender bem. As falas estão em português do Brasil e não devem ser traduzidas.

São 12 trechos curtos, todos com menos de 10 segundos. Cada prompt já vem completo: copie o bloco inteiro.

## Como usar

1. **Envie as imagens de referência.** Elas já estão recortadas, com um boneco por imagem e sem texto, na pasta `referencias/`: `abacaxao_frente.png`, `abacaxao_lado.png`, `caxinho_frente.png` e `caxinho_lado.png`.
2. **Envie as imagens junto com o prompt**, se a ferramenta aceitar imagem de referência. Use as mesmas em todos os trechos. Se couber mais uma, envie o cenário indicado na cena.
3. **Se a ferramenta só aceitar uma imagem inicial**, monte antes uma imagem parada com os dois irmãos no cenário e use essa imagem como começo do vídeo.
4. **Escolha o formato 9:16 (vertical)** e uma duração igual ou maior que a do trecho. Corte a sobra na edição.
5. **Para continuar uma cena**, use o último quadro do trecho anterior como imagem inicial do próximo, se a ferramenta permitir. No trecho C da cena 5 não faça isso, porque ele começa com um corte para o rosto do Caxinho.
6. **Cole o prompt negativo** no campo próprio. Se esse campo não existir, cole no fim do prompt, depois da palavra `Avoid:`.
7. **Confira antes de aceitar:** mesma roupa, mesma altura, coroa de folhas certa, número 2 na camiseta, e a boca de quem está falando. Se errar, gere de novo. Mude uma coisa por vez.

**Se a voz sair ruim ou mudar entre os trechos:** gere sem fala e use os áudios prontos de `../audio/` na edição. O movimento da boca pode não bater com o áudio.

**Se a faixa do torneio sair com letras erradas:** peça a faixa em branco (`blank banner, no text`) e escreva "TORNEIO DO MAIS FORTE" na edição.

O resultado muda a cada geração e não vai ficar idêntico às imagens deste projeto.

## Prompt negativo (serve para todos os trechos)

```text
subtitles, captions, watermark, logo, brand names, extra text, misspelled text, extra characters, duplicated character, crowd, human head, human hair, extra fingers, extra arms, deformed hands, missing leaf crown, changing clothes, changing body size, both brothers the same height, weapons, blood, flat 2D cartoon, plastic toy look, low resolution, flicker, warped face, shaky camera, English speech, wrong character speaking
```

## Descrições fixas

Estes blocos já estão dentro de cada prompt. Se for criar uma cena nova, copie daqui sem mudar as palavras: é isso que ajuda a manter os personagens iguais.

### Estilo
```text
Vertical 9:16 video. High-end cinematic 3D animated film look, physically based rendering, detailed fruit-skin, fabric, brick and concrete textures, soft subsurface scattering on the skin, fine dust in the air, natural color. Original characters with stylized human bodies and large pineapple heads.
```

### Abacaxão
```text
ABACAXÃO, the older and stronger brother: about 1.90 m tall, very muscular, broad shoulders, smooth golden-orange skin. His whole head is a large ripe pineapple, amber-orange diamond-patterned rind around the sides and chin, with a tall, dense, spiky crown of green leaves. Smooth golden face set in the front of the fruit, big round brown eyes, thick dark-brown eyebrows, small human nose, wide mouth with white teeth. White ribbed tank top, thick gold chain with a small diamond-shaped pendant, red wristband on his left wrist, faded blue jeans bunched at the ankles, tan lace-up work boots. Kind, protective, naive.
```

### Caxinho
```text
CAXINHO, the younger and weaker brother: about 1.50 m tall, clearly much shorter than his brother, very skinny, thin arms and legs, yellow-gold skin. His whole head is a pineapple, a bit oversized for his thin body, greener olive-yellow diamond-patterned rind, with a short, sparse, messy crown of green leaves. Smooth yellow face set in the front of the fruit, big expressive brown eyes, thick dark-brown eyebrows, small human nose, thin expressive mouth, often a sly half-smile. Oversized red T-shirt with a large worn white number 2 on the chest, thin green bracelet on his left wrist, light-blue denim shorts with frayed hems, blue-and-white flip-flops. Friendly on the outside, envious inside.
```

### Laje (cenas 1, 2 e 3)
```text
A concrete rooftop terrace with an improvised gym in a Brazilian hillside neighborhood. Large blue plastic water tank on orange bricks on the left, low exposed-brick wall with peeling plaster behind, potted plants, wooden crate, coiled green hose, wooden weight bench and a rusty rack holding a barbell with blue-and-cream cans on the right. On the cracked concrete floor, a homemade barbell: a steel bar with a cement-filled can at each end, one painted red and cream, the other yellow and cream. Clothesline with colorful laundry, utility pole with tangled wires, stacked brick and painted houses climbing the hill, a long stairway, distant sea and hills.
```
Luz de dia (cena 1): `Bright late-afternoon-style warm daylight, pale blue sky, low sun, long soft shadows.`

Luz de entardecer (cenas 2 e 3): `Golden sunset light, orange hazy sky, deep warm shadows, a few lit windows on the hill.`

### Rua do torneio (cenas 4 e 5)
```text
A narrow cobblestone street in a Brazilian hillside neighborhood. A long, worn concrete stairway climbs in the center background. Left: a low wall with colorful abstract graffiti, exposed brick, a big banana-like plant and a rusty green barrel. Right: a brick house with peeling plaster, a barred window, a drainpipe and terracotta potted plants. Overhead wires and hanging laundry. A cream cloth banner with red stripes hangs across the top and reads exactly "TORNEIO DO MAIS FORTE". Two identical homemade barbells lie on the cobblestones, one in front of each brother; each is a steel bar with one red-and-cream can and one yellow-and-cream can.
```
Luz: `Warm sunny daylight, crisp shadows of leaves and wires on the stairs, warm bounce light from the walls.`

## Cena 1: O desafio

Duração total: 13,2 s. Imagem do cenário: `../cenarios/laje_dia.png`

### Cena 1, trecho A (cerca de 4,8 s)

```text
Vertical 9:16 video. High-end cinematic 3D animated film look, physically based rendering, detailed fruit-skin, fabric, brick and concrete textures, soft subsurface scattering on the skin, fine dust in the air, natural color. Original characters with stylized human bodies and large pineapple heads.

CHARACTERS:
ABACAXÃO, the older and stronger brother: about 1.90 m tall, very muscular, broad shoulders, smooth golden-orange skin. His whole head is a large ripe pineapple, amber-orange diamond-patterned rind around the sides and chin, with a tall, dense, spiky crown of green leaves. Smooth golden face set in the front of the fruit, big round brown eyes, thick dark-brown eyebrows, small human nose, wide mouth with white teeth. White ribbed tank top, thick gold chain with a small diamond-shaped pendant, red wristband on his left wrist, faded blue jeans bunched at the ankles, tan lace-up work boots. Kind, protective, naive.

CAXINHO, the younger and weaker brother: about 1.50 m tall, clearly much shorter than his brother, very skinny, thin arms and legs, yellow-gold skin. His whole head is a pineapple, a bit oversized for his thin body, greener olive-yellow diamond-patterned rind, with a short, sparse, messy crown of green leaves. Smooth yellow face set in the front of the fruit, big expressive brown eyes, thick dark-brown eyebrows, small human nose, thin expressive mouth, often a sly half-smile. Oversized red T-shirt with a large worn white number 2 on the chest, thin green bracelet on his left wrist, light-blue denim shorts with frayed hems, blue-and-white flip-flops. Friendly on the outside, envious inside.

LOCATION: A concrete rooftop terrace with an improvised gym in a Brazilian hillside neighborhood. Large blue plastic water tank on orange bricks on the left, low exposed-brick wall with peeling plaster behind, potted plants, wooden crate, coiled green hose, wooden weight bench and a rusty rack holding a barbell with blue-and-cream cans on the right. On the cracked concrete floor, a homemade barbell: a steel bar with a cement-filled can at each end, one painted red and cream, the other yellow and cream. Clothesline with colorful laundry, utility pole with tangled wires, stacked brick and painted houses climbing the hill, a long stairway, distant sea and hills.

LIGHT: Bright late-afternoon-style warm daylight, pale blue sky, low sun, long soft shadows.

CAMERA: Locked-off camera at chest height, full-body wide shot, both brothers visible from crown to feet, background slightly out of focus. Abacaxão stands on the left, Caxinho on the right.

ACTION: The brothers face each other with the barbell on the floor between them. Caxinho points up at his brother, leaning in to challenge him. Abacaxão smiles, crosses his big arms and tilts his head, amused, glancing down at the barbell.

DIALOGUE, spoken in Brazilian Portuguese, casual street tone, accurate lip sync, only the named character moves the mouth, in this exact order:
- Caxinho (higher, raspy, cheeky young male voice, angry): "Amanhã eu acabo com você, meu irmão!"
- Abacaxão (deep, warm adult male voice, cheerful): "Você, Caxinho? Nem levanta esse peso!"

SOUND: light wind and distant neighborhood ambience. No narration, no on-screen subtitles.
```

### Cena 1, trecho B (cerca de 4,1 s)

```text
Vertical 9:16 video. High-end cinematic 3D animated film look, physically based rendering, detailed fruit-skin, fabric, brick and concrete textures, soft subsurface scattering on the skin, fine dust in the air, natural color. Original characters with stylized human bodies and large pineapple heads.

CHARACTERS:
ABACAXÃO, the older and stronger brother: about 1.90 m tall, very muscular, broad shoulders, smooth golden-orange skin. His whole head is a large ripe pineapple, amber-orange diamond-patterned rind around the sides and chin, with a tall, dense, spiky crown of green leaves. Smooth golden face set in the front of the fruit, big round brown eyes, thick dark-brown eyebrows, small human nose, wide mouth with white teeth. White ribbed tank top, thick gold chain with a small diamond-shaped pendant, red wristband on his left wrist, faded blue jeans bunched at the ankles, tan lace-up work boots. Kind, protective, naive.

CAXINHO, the younger and weaker brother: about 1.50 m tall, clearly much shorter than his brother, very skinny, thin arms and legs, yellow-gold skin. His whole head is a pineapple, a bit oversized for his thin body, greener olive-yellow diamond-patterned rind, with a short, sparse, messy crown of green leaves. Smooth yellow face set in the front of the fruit, big expressive brown eyes, thick dark-brown eyebrows, small human nose, thin expressive mouth, often a sly half-smile. Oversized red T-shirt with a large worn white number 2 on the chest, thin green bracelet on his left wrist, light-blue denim shorts with frayed hems, blue-and-white flip-flops. Friendly on the outside, envious inside.

LOCATION: A concrete rooftop terrace with an improvised gym in a Brazilian hillside neighborhood. Large blue plastic water tank on orange bricks on the left, low exposed-brick wall with peeling plaster behind, potted plants, wooden crate, coiled green hose, wooden weight bench and a rusty rack holding a barbell with blue-and-cream cans on the right. On the cracked concrete floor, a homemade barbell: a steel bar with a cement-filled can at each end, one painted red and cream, the other yellow and cream. Clothesline with colorful laundry, utility pole with tangled wires, stacked brick and painted houses climbing the hill, a long stairway, distant sea and hills.

LIGHT: Bright late-afternoon-style warm daylight, pale blue sky, low sun, long soft shadows.

CAMERA: Locked-off camera at chest height, full-body wide shot, both brothers visible from crown to feet, background slightly out of focus. Abacaxão stands on the left, Caxinho on the right.

ACTION: Caxinho says the first sentence, bends down, grabs the barbell and strains, his thin arms shaking. The barbell barely leaves the floor. He drops it, loses his balance and falls sitting on the floor. Sitting, he says the second sentence with a pained, comic face. Abacaxão looks surprised and worried.

DIALOGUE, spoken in Brazilian Portuguese, casual street tone, accurate lip sync, only the named character moves the mouth, in this exact order:
- Caxinho (higher, raspy, cheeky young male voice, surprised): "Levanto sim! Ai, minhas costas!"

SOUND: metal scraping, a soft thud and a metal clank. No narration, no on-screen subtitles.
```

### Cena 1, trecho C (cerca de 4,3 s)

```text
Vertical 9:16 video. High-end cinematic 3D animated film look, physically based rendering, detailed fruit-skin, fabric, brick and concrete textures, soft subsurface scattering on the skin, fine dust in the air, natural color. Original characters with stylized human bodies and large pineapple heads.

CHARACTERS:
ABACAXÃO, the older and stronger brother: about 1.90 m tall, very muscular, broad shoulders, smooth golden-orange skin. His whole head is a large ripe pineapple, amber-orange diamond-patterned rind around the sides and chin, with a tall, dense, spiky crown of green leaves. Smooth golden face set in the front of the fruit, big round brown eyes, thick dark-brown eyebrows, small human nose, wide mouth with white teeth. White ribbed tank top, thick gold chain with a small diamond-shaped pendant, red wristband on his left wrist, faded blue jeans bunched at the ankles, tan lace-up work boots. Kind, protective, naive.

CAXINHO, the younger and weaker brother: about 1.50 m tall, clearly much shorter than his brother, very skinny, thin arms and legs, yellow-gold skin. His whole head is a pineapple, a bit oversized for his thin body, greener olive-yellow diamond-patterned rind, with a short, sparse, messy crown of green leaves. Smooth yellow face set in the front of the fruit, big expressive brown eyes, thick dark-brown eyebrows, small human nose, thin expressive mouth, often a sly half-smile. Oversized red T-shirt with a large worn white number 2 on the chest, thin green bracelet on his left wrist, light-blue denim shorts with frayed hems, blue-and-white flip-flops. Friendly on the outside, envious inside.

LOCATION: A concrete rooftop terrace with an improvised gym in a Brazilian hillside neighborhood. Large blue plastic water tank on orange bricks on the left, low exposed-brick wall with peeling plaster behind, potted plants, wooden crate, coiled green hose, wooden weight bench and a rusty rack holding a barbell with blue-and-cream cans on the right. On the cracked concrete floor, a homemade barbell: a steel bar with a cement-filled can at each end, one painted red and cream, the other yellow and cream. Clothesline with colorful laundry, utility pole with tangled wires, stacked brick and painted houses climbing the hill, a long stairway, distant sea and hills.

LIGHT: Bright late-afternoon-style warm daylight, pale blue sky, low sun, long soft shadows.

CAMERA: Locked-off camera at chest height, full-body wide shot, both brothers visible from crown to feet, background slightly out of focus. Abacaxão stands on the left, Caxinho on the right.

ACTION: Caxinho starts sitting on the floor. Abacaxão steps closer, puts a hand on his shoulder and helps him stand up. Back on his feet, Caxinho frowns and flexes a tiny biceps with great pride. Abacaxão crosses his arms and smiles with affection.

DIALOGUE, spoken in Brazilian Portuguese, casual street tone, accurate lip sync, only the named character moves the mouth, in this exact order:
- Abacaxão (deep, warm adult male voice, cheerful): "Calma, eu te ajudo, irmão."
- Caxinho (higher, raspy, cheeky young male voice, angry): "Eu ainda vou ser o mais forte!"

SOUND: two footsteps. No narration, no on-screen subtitles.
```

## Cena 2: O treino

Duração total: 13,6 s. Imagem do cenário: `../cenarios/laje_entardecer.png`

### Cena 2, trecho A (cerca de 7,4 s)

```text
Vertical 9:16 video. High-end cinematic 3D animated film look, physically based rendering, detailed fruit-skin, fabric, brick and concrete textures, soft subsurface scattering on the skin, fine dust in the air, natural color. Original characters with stylized human bodies and large pineapple heads.

CHARACTERS:
ABACAXÃO, the older and stronger brother: about 1.90 m tall, very muscular, broad shoulders, smooth golden-orange skin. His whole head is a large ripe pineapple, amber-orange diamond-patterned rind around the sides and chin, with a tall, dense, spiky crown of green leaves. Smooth golden face set in the front of the fruit, big round brown eyes, thick dark-brown eyebrows, small human nose, wide mouth with white teeth. White ribbed tank top, thick gold chain with a small diamond-shaped pendant, red wristband on his left wrist, faded blue jeans bunched at the ankles, tan lace-up work boots. Kind, protective, naive.

CAXINHO, the younger and weaker brother: about 1.50 m tall, clearly much shorter than his brother, very skinny, thin arms and legs, yellow-gold skin. His whole head is a pineapple, a bit oversized for his thin body, greener olive-yellow diamond-patterned rind, with a short, sparse, messy crown of green leaves. Smooth yellow face set in the front of the fruit, big expressive brown eyes, thick dark-brown eyebrows, small human nose, thin expressive mouth, often a sly half-smile. Oversized red T-shirt with a large worn white number 2 on the chest, thin green bracelet on his left wrist, light-blue denim shorts with frayed hems, blue-and-white flip-flops. Friendly on the outside, envious inside.

LOCATION: A concrete rooftop terrace with an improvised gym in a Brazilian hillside neighborhood. Large blue plastic water tank on orange bricks on the left, low exposed-brick wall with peeling plaster behind, potted plants, wooden crate, coiled green hose, wooden weight bench and a rusty rack holding a barbell with blue-and-cream cans on the right. On the cracked concrete floor, a homemade barbell: a steel bar with a cement-filled can at each end, one painted red and cream, the other yellow and cream. Clothesline with colorful laundry, utility pole with tangled wires, stacked brick and painted houses climbing the hill, a long stairway, distant sea and hills.

LIGHT: Golden sunset light, orange hazy sky, deep warm shadows, a few lit windows on the hill.

CAMERA: Locked-off camera at chest height, full-body wide shot, both brothers visible from crown to feet, background slightly out of focus. Abacaxão stands on the left, Caxinho on the right.

ACTION: Abacaxão talks with open, friendly hand gestures. Caxinho is surprised and gestures back with a questioning look. Abacaxão takes one step closer and rests a hand on his brother's shoulder in a protective way.

DIALOGUE, spoken in Brazilian Portuguese, casual street tone, accurate lip sync, only the named character moves the mouth, in this exact order:
- Abacaxão (deep, warm adult male voice, cheerful): "Amanhã tem o torneio. Vou te treinar!"
- Caxinho (higher, raspy, cheeky young male voice, surprised): "Mas você também compete. Por que me ajuda?"
- Abacaxão (deep, warm adult male voice, cheerful): "Porque eu sempre cuido de você."

SOUND: light wind and distant neighborhood ambience. No narration, no on-screen subtitles.
```

### Cena 2, trecho B (cerca de 6,2 s)

```text
Vertical 9:16 video. High-end cinematic 3D animated film look, physically based rendering, detailed fruit-skin, fabric, brick and concrete textures, soft subsurface scattering on the skin, fine dust in the air, natural color. Original characters with stylized human bodies and large pineapple heads.

CHARACTERS:
ABACAXÃO, the older and stronger brother: about 1.90 m tall, very muscular, broad shoulders, smooth golden-orange skin. His whole head is a large ripe pineapple, amber-orange diamond-patterned rind around the sides and chin, with a tall, dense, spiky crown of green leaves. Smooth golden face set in the front of the fruit, big round brown eyes, thick dark-brown eyebrows, small human nose, wide mouth with white teeth. White ribbed tank top, thick gold chain with a small diamond-shaped pendant, red wristband on his left wrist, faded blue jeans bunched at the ankles, tan lace-up work boots. Kind, protective, naive.

CAXINHO, the younger and weaker brother: about 1.50 m tall, clearly much shorter than his brother, very skinny, thin arms and legs, yellow-gold skin. His whole head is a pineapple, a bit oversized for his thin body, greener olive-yellow diamond-patterned rind, with a short, sparse, messy crown of green leaves. Smooth yellow face set in the front of the fruit, big expressive brown eyes, thick dark-brown eyebrows, small human nose, thin expressive mouth, often a sly half-smile. Oversized red T-shirt with a large worn white number 2 on the chest, thin green bracelet on his left wrist, light-blue denim shorts with frayed hems, blue-and-white flip-flops. Friendly on the outside, envious inside.

LOCATION: A concrete rooftop terrace with an improvised gym in a Brazilian hillside neighborhood. Large blue plastic water tank on orange bricks on the left, low exposed-brick wall with peeling plaster behind, potted plants, wooden crate, coiled green hose, wooden weight bench and a rusty rack holding a barbell with blue-and-cream cans on the right. On the cracked concrete floor, a homemade barbell: a steel bar with a cement-filled can at each end, one painted red and cream, the other yellow and cream. Clothesline with colorful laundry, utility pole with tangled wires, stacked brick and painted houses climbing the hill, a long stairway, distant sea and hills.

LIGHT: Golden sunset light, orange hazy sky, deep warm shadows, a few lit windows on the hill.

CAMERA: Locked-off camera at chest height, full-body wide shot, both brothers visible from crown to feet, background slightly out of focus. Abacaxão stands on the left, Caxinho on the right.

ACTION: Caxinho glances at the camera for an instant with a sly half-smile, then points at the barbell on the floor and crosses his arms. Abacaxão looks surprised, then grins, bends down, grabs the barbell and lifts it above his head in one powerful move right at the end.

DIALOGUE, spoken in Brazilian Portuguese, casual street tone, accurate lip sync, only the named character moves the mouth, in this exact order:
- Caxinho (higher, raspy, cheeky young male voice, sly): "Então levanta cem vezes, pra eu aprender!"
- Abacaxão (deep, warm adult male voice, cheerful): "Cem? Deixa comigo!"

SOUND: heavy metal lifting. No narration, no on-screen subtitles.
```

## Cena 3: A trapaça

Duração total: 14,8 s. Imagem do cenário: `../cenarios/laje_entardecer.png`

### Cena 3, trecho A (cerca de 6,8 s)

```text
Vertical 9:16 video. High-end cinematic 3D animated film look, physically based rendering, detailed fruit-skin, fabric, brick and concrete textures, soft subsurface scattering on the skin, fine dust in the air, natural color. Original characters with stylized human bodies and large pineapple heads.

CHARACTERS:
ABACAXÃO, the older and stronger brother: about 1.90 m tall, very muscular, broad shoulders, smooth golden-orange skin. His whole head is a large ripe pineapple, amber-orange diamond-patterned rind around the sides and chin, with a tall, dense, spiky crown of green leaves. Smooth golden face set in the front of the fruit, big round brown eyes, thick dark-brown eyebrows, small human nose, wide mouth with white teeth. White ribbed tank top, thick gold chain with a small diamond-shaped pendant, red wristband on his left wrist, faded blue jeans bunched at the ankles, tan lace-up work boots. Kind, protective, naive.

CAXINHO, the younger and weaker brother: about 1.50 m tall, clearly much shorter than his brother, very skinny, thin arms and legs, yellow-gold skin. His whole head is a pineapple, a bit oversized for his thin body, greener olive-yellow diamond-patterned rind, with a short, sparse, messy crown of green leaves. Smooth yellow face set in the front of the fruit, big expressive brown eyes, thick dark-brown eyebrows, small human nose, thin expressive mouth, often a sly half-smile. Oversized red T-shirt with a large worn white number 2 on the chest, thin green bracelet on his left wrist, light-blue denim shorts with frayed hems, blue-and-white flip-flops. Friendly on the outside, envious inside.

LOCATION: A concrete rooftop terrace with an improvised gym in a Brazilian hillside neighborhood. Large blue plastic water tank on orange bricks on the left, low exposed-brick wall with peeling plaster behind, potted plants, wooden crate, coiled green hose, wooden weight bench and a rusty rack holding a barbell with blue-and-cream cans on the right. The floor is cracked concrete. Abacaxão holds the homemade barbell at the start: a steel bar with a cement-filled can at each end, one painted red and cream, the other yellow and cream. Clothesline with colorful laundry, utility pole with tangled wires, stacked brick and painted houses climbing the hill, a long stairway, distant sea and hills.

LIGHT: Golden sunset light, orange hazy sky, deep warm shadows, a few lit windows on the hill.

CAMERA: Locked-off camera at chest height, full-body wide shot, both brothers visible from crown to feet, background slightly out of focus. Abacaxão stands on the left, Caxinho on the right.

ACTION: Abacaxão finishes his last repetitions with the barbell overhead, arms trembling. He puts it down heavily and bends over, hands on his knees, breathing hard, small drops of sweat on his face. Caxinho watches with crossed arms, then opens his hands and talks with fake kindness.

DIALOGUE, spoken in Brazilian Portuguese, casual street tone, accurate lip sync, only the named character moves the mouth, in this exact order:
- Abacaxão (deep, warm adult male voice, exhausted): "Noventa e nove, cem! Acabaram meus braços."
- Caxinho (higher, raspy, cheeky young male voice, cheerful): "Perfeito! Descansa, que eu arrumo os pesos."

SOUND: heavy metal hitting concrete, panting. No narration, no on-screen subtitles.
```

### Cena 3, trecho B (cerca de 8,0 s)

```text
Vertical 9:16 video. High-end cinematic 3D animated film look, physically based rendering, detailed fruit-skin, fabric, brick and concrete textures, soft subsurface scattering on the skin, fine dust in the air, natural color. Original characters with stylized human bodies and large pineapple heads.

CHARACTERS:
ABACAXÃO, the older and stronger brother: about 1.90 m tall, very muscular, broad shoulders, smooth golden-orange skin. His whole head is a large ripe pineapple, amber-orange diamond-patterned rind around the sides and chin, with a tall, dense, spiky crown of green leaves. Smooth golden face set in the front of the fruit, big round brown eyes, thick dark-brown eyebrows, small human nose, wide mouth with white teeth. White ribbed tank top, thick gold chain with a small diamond-shaped pendant, red wristband on his left wrist, faded blue jeans bunched at the ankles, tan lace-up work boots. Kind, protective, naive.

CAXINHO, the younger and weaker brother: about 1.50 m tall, clearly much shorter than his brother, very skinny, thin arms and legs, yellow-gold skin. His whole head is a pineapple, a bit oversized for his thin body, greener olive-yellow diamond-patterned rind, with a short, sparse, messy crown of green leaves. Smooth yellow face set in the front of the fruit, big expressive brown eyes, thick dark-brown eyebrows, small human nose, thin expressive mouth, often a sly half-smile. Oversized red T-shirt with a large worn white number 2 on the chest, thin green bracelet on his left wrist, light-blue denim shorts with frayed hems, blue-and-white flip-flops. Friendly on the outside, envious inside.

LOCATION: A concrete rooftop terrace with an improvised gym in a Brazilian hillside neighborhood. Large blue plastic water tank on orange bricks on the left, low exposed-brick wall with peeling plaster behind, potted plants, wooden crate, coiled green hose, wooden weight bench and a rusty rack holding a barbell with blue-and-cream cans on the right. On the cracked concrete floor, a homemade barbell: a steel bar with a cement-filled can at each end, one painted red and cream, the other yellow and cream. Clothesline with colorful laundry, utility pole with tangled wires, stacked brick and painted houses climbing the hill, a long stairway, distant sea and hills.

LIGHT: Golden sunset light, orange hazy sky, deep warm shadows, a few lit windows on the hill.

CAMERA: Locked-off full-body wide shot at chest height, Abacaxão on the left, Caxinho on the right. After Abacaxão leaves, cut to a medium shot of Caxinho alone. For the last sentence, cut back to the full-body wide shot.

ACTION: Abacaxão, tired and grateful, rests a hand on Caxinho's shoulder and speaks. Then he turns and walks slowly out of frame to the left. For about two seconds nobody speaks. Caxinho waves goodbye with a smile. Only when he is alone does his smile turn sly; he looks at the camera, tells his plan in a low voice, points at the barbell and at the end rests one foot on it.

DIALOGUE, spoken in Brazilian Portuguese, casual street tone, accurate lip sync, only the named character moves the mouth, in this exact order:
- Abacaxão (deep, warm adult male voice, cheerful): "Você é o melhor irmão do mundo."
- Caxinho (higher, raspy, cheeky young male voice, sly): "Coitado. O dele vai cheio de cimento. O meu vai vazio!"

SOUND: slow footsteps moving away, then a light tap on a hollow can. No narration, no on-screen subtitles.
```

## Cena 4: O torneio

Duração total: 13,5 s. Imagem do cenário: `../cenarios/rua_dia.png`

### Cena 4, trecho A (cerca de 7,3 s)

```text
Vertical 9:16 video. High-end cinematic 3D animated film look, physically based rendering, detailed fruit-skin, fabric, brick and concrete textures, soft subsurface scattering on the skin, fine dust in the air, natural color. Original characters with stylized human bodies and large pineapple heads.

CHARACTERS:
ABACAXÃO, the older and stronger brother: about 1.90 m tall, very muscular, broad shoulders, smooth golden-orange skin. His whole head is a large ripe pineapple, amber-orange diamond-patterned rind around the sides and chin, with a tall, dense, spiky crown of green leaves. Smooth golden face set in the front of the fruit, big round brown eyes, thick dark-brown eyebrows, small human nose, wide mouth with white teeth. White ribbed tank top, thick gold chain with a small diamond-shaped pendant, red wristband on his left wrist, faded blue jeans bunched at the ankles, tan lace-up work boots. Kind, protective, naive.

CAXINHO, the younger and weaker brother: about 1.50 m tall, clearly much shorter than his brother, very skinny, thin arms and legs, yellow-gold skin. His whole head is a pineapple, a bit oversized for his thin body, greener olive-yellow diamond-patterned rind, with a short, sparse, messy crown of green leaves. Smooth yellow face set in the front of the fruit, big expressive brown eyes, thick dark-brown eyebrows, small human nose, thin expressive mouth, often a sly half-smile. Oversized red T-shirt with a large worn white number 2 on the chest, thin green bracelet on his left wrist, light-blue denim shorts with frayed hems, blue-and-white flip-flops. Friendly on the outside, envious inside.

LOCATION: A narrow cobblestone street in a Brazilian hillside neighborhood. A long, worn concrete stairway climbs in the center background. Left: a low wall with colorful abstract graffiti, exposed brick, a big banana-like plant and a rusty green barrel. Right: a brick house with peeling plaster, a barred window, a drainpipe and terracotta potted plants. Overhead wires and hanging laundry. A cream cloth banner with red stripes hangs across the top and reads exactly "TORNEIO DO MAIS FORTE". Two identical homemade barbells lie on the cobblestones, one in front of each brother; each is a steel bar with one red-and-cream can and one yellow-and-cream can.

LIGHT: Warm sunny daylight, crisp shadows of leaves and wires on the stairs, warm bounce light from the walls.

CAMERA: Locked-off camera at chest height, full-body wide shot, both brothers visible from crown to feet, background slightly out of focus. Abacaxão stands on the left, Caxinho on the right.

ACTION: Caxinho opens his arms and shows the two barbells. Abacaxão, friendly, puts a hand on his brother's shoulder and wishes him luck, then steps back to his own barbell. Caxinho glances at the camera with a sly look and crosses his arms. Abacaxão starts to bend over his barbell.

DIALOGUE, spoken in Brazilian Portuguese, casual street tone, accurate lip sync, only the named character moves the mouth, in this exact order:
- Caxinho (higher, raspy, cheeky young male voice, cheerful): "Chegou a hora! Um peso pra cada um."
- Abacaxão (deep, warm adult male voice, cheerful): "Boa sorte, Caxinho. Que vença o mais forte!"
- Caxinho (higher, raspy, cheeky young male voice, sly): "Pode ir primeiro, irmão."

SOUND: distant street sounds. No narration, no on-screen subtitles.
```

### Cena 4, trecho B (cerca de 6,2 s)

```text
Vertical 9:16 video. High-end cinematic 3D animated film look, physically based rendering, detailed fruit-skin, fabric, brick and concrete textures, soft subsurface scattering on the skin, fine dust in the air, natural color. Original characters with stylized human bodies and large pineapple heads.

CHARACTERS:
ABACAXÃO, the older and stronger brother: about 1.90 m tall, very muscular, broad shoulders, smooth golden-orange skin. His whole head is a large ripe pineapple, amber-orange diamond-patterned rind around the sides and chin, with a tall, dense, spiky crown of green leaves. Smooth golden face set in the front of the fruit, big round brown eyes, thick dark-brown eyebrows, small human nose, wide mouth with white teeth. White ribbed tank top, thick gold chain with a small diamond-shaped pendant, red wristband on his left wrist, faded blue jeans bunched at the ankles, tan lace-up work boots. Kind, protective, naive.

CAXINHO, the younger and weaker brother: about 1.50 m tall, clearly much shorter than his brother, very skinny, thin arms and legs, yellow-gold skin. His whole head is a pineapple, a bit oversized for his thin body, greener olive-yellow diamond-patterned rind, with a short, sparse, messy crown of green leaves. Smooth yellow face set in the front of the fruit, big expressive brown eyes, thick dark-brown eyebrows, small human nose, thin expressive mouth, often a sly half-smile. Oversized red T-shirt with a large worn white number 2 on the chest, thin green bracelet on his left wrist, light-blue denim shorts with frayed hems, blue-and-white flip-flops. Friendly on the outside, envious inside.

LOCATION: A narrow cobblestone street in a Brazilian hillside neighborhood. A long, worn concrete stairway climbs in the center background. Left: a low wall with colorful abstract graffiti, exposed brick, a big banana-like plant and a rusty green barrel. Right: a brick house with peeling plaster, a barred window, a drainpipe and terracotta potted plants. Overhead wires and hanging laundry. A cream cloth banner with red stripes hangs across the top and reads exactly "TORNEIO DO MAIS FORTE". Two identical homemade barbells lie on the cobblestones, one in front of each brother; each is a steel bar with one red-and-cream can and one yellow-and-cream can.

LIGHT: Warm sunny daylight, crisp shadows of leaves and wires on the stairs, warm bounce light from the walls.

CAMERA: Locked-off camera at chest height, full-body wide shot, both brothers visible from crown to feet, background slightly out of focus. Abacaxão stands on the left, Caxinho on the right.

ACTION: Abacaxão grips his barbell and pulls with all his strength, muscles tense, body shaking, but the barbell does not move at all. He looks confused, tries again and fails, then lets go and bends over, tired. Caxinho grabs his own barbell and lifts it above his head in one quick, effortless move, smiling at the camera. Abacaxão stares, shocked.

DIALOGUE, spoken in Brazilian Portuguese, casual street tone, accurate lip sync, only the named character moves the mouth, in this exact order:
- Abacaxão (deep, warm adult male voice, surprised): "Que peso é esse? Não sai do chão!"
- Caxinho (higher, raspy, cheeky young male voice, cheerful): "Olha pra mim, então!"

SOUND: metal creaking under effort, then a light tin rattle. No narration, no on-screen subtitles.
```

## Cena 5: A virada

Duração total: 14,7 s. Imagem do cenário: `../cenarios/rua_dia.png`

### Cena 5, trecho A (cerca de 6,0 s)

```text
Vertical 9:16 video. High-end cinematic 3D animated film look, physically based rendering, detailed fruit-skin, fabric, brick and concrete textures, soft subsurface scattering on the skin, fine dust in the air, natural color. Original characters with stylized human bodies and large pineapple heads.

CHARACTERS:
ABACAXÃO, the older and stronger brother: about 1.90 m tall, very muscular, broad shoulders, smooth golden-orange skin. His whole head is a large ripe pineapple, amber-orange diamond-patterned rind around the sides and chin, with a tall, dense, spiky crown of green leaves. Smooth golden face set in the front of the fruit, big round brown eyes, thick dark-brown eyebrows, small human nose, wide mouth with white teeth. White ribbed tank top, thick gold chain with a small diamond-shaped pendant, red wristband on his left wrist, faded blue jeans bunched at the ankles, tan lace-up work boots. Kind, protective, naive.

CAXINHO, the younger and weaker brother: about 1.50 m tall, clearly much shorter than his brother, very skinny, thin arms and legs, yellow-gold skin. His whole head is a pineapple, a bit oversized for his thin body, greener olive-yellow diamond-patterned rind, with a short, sparse, messy crown of green leaves. Smooth yellow face set in the front of the fruit, big expressive brown eyes, thick dark-brown eyebrows, small human nose, thin expressive mouth, often a sly half-smile. Oversized red T-shirt with a large worn white number 2 on the chest, thin green bracelet on his left wrist, light-blue denim shorts with frayed hems, blue-and-white flip-flops. Friendly on the outside, envious inside.

LOCATION: A narrow cobblestone street in a Brazilian hillside neighborhood. A long, worn concrete stairway climbs in the center background. Left: a low wall with colorful abstract graffiti, exposed brick, a big banana-like plant and a rusty green barrel. Right: a brick house with peeling plaster, a barred window, a drainpipe and terracotta potted plants. Overhead wires and hanging laundry. A cream cloth banner with red stripes hangs across the top and reads exactly "TORNEIO DO MAIS FORTE". Two identical homemade barbells: Abacaxão's lies on the cobblestones in front of him, Caxinho's is in his hands at the start; each is a steel bar with one red-and-cream can and one yellow-and-cream can.

LIGHT: Warm sunny daylight, crisp shadows of leaves and wires on the stairs, warm bounce light from the walls.

CAMERA: Locked-off camera at chest height, full-body wide shot, both brothers visible from crown to feet, background slightly out of focus. Abacaxão stands on the left, Caxinho on the right.

ACTION: Caxinho starts with his barbell held overhead, celebrating. He drops it: it hits the cobblestones, bounces lightly and rolls a little, clearly empty and light, with a hollow tin sound. He raises his fists. Abacaxão looks at the barbell, understands the trick, frowns and points at it, then looks at his brother, hurt and angry.

DIALOGUE, spoken in Brazilian Portuguese, casual street tone, accurate lip sync, only the named character moves the mouth, in this exact order:
- Caxinho (higher, raspy, cheeky young male voice, cheerful): "Ganhei! Sou o mais forte do morro!"
- Abacaxão (deep, warm adult male voice, angry): "Esse peso está vazio! Você me enganou, Caxinho?"

SOUND: a hollow empty can hitting stone. No narration, no on-screen subtitles.
```

### Cena 5, trecho B (cerca de 5,8 s)

```text
Vertical 9:16 video. High-end cinematic 3D animated film look, physically based rendering, detailed fruit-skin, fabric, brick and concrete textures, soft subsurface scattering on the skin, fine dust in the air, natural color. Original characters with stylized human bodies and large pineapple heads.

CHARACTERS:
ABACAXÃO, the older and stronger brother: about 1.90 m tall, very muscular, broad shoulders, smooth golden-orange skin. His whole head is a large ripe pineapple, amber-orange diamond-patterned rind around the sides and chin, with a tall, dense, spiky crown of green leaves. Smooth golden face set in the front of the fruit, big round brown eyes, thick dark-brown eyebrows, small human nose, wide mouth with white teeth. White ribbed tank top, thick gold chain with a small diamond-shaped pendant, red wristband on his left wrist, faded blue jeans bunched at the ankles, tan lace-up work boots. Kind, protective, naive.

CAXINHO, the younger and weaker brother: about 1.50 m tall, clearly much shorter than his brother, very skinny, thin arms and legs, yellow-gold skin. His whole head is a pineapple, a bit oversized for his thin body, greener olive-yellow diamond-patterned rind, with a short, sparse, messy crown of green leaves. Smooth yellow face set in the front of the fruit, big expressive brown eyes, thick dark-brown eyebrows, small human nose, thin expressive mouth, often a sly half-smile. Oversized red T-shirt with a large worn white number 2 on the chest, thin green bracelet on his left wrist, light-blue denim shorts with frayed hems, blue-and-white flip-flops. Friendly on the outside, envious inside.

LOCATION: A narrow cobblestone street in a Brazilian hillside neighborhood. A long, worn concrete stairway climbs in the center background. Left: a low wall with colorful abstract graffiti, exposed brick, a big banana-like plant and a rusty green barrel. Right: a brick house with peeling plaster, a barred window, a drainpipe and terracotta potted plants. Overhead wires and hanging laundry. A cream cloth banner with red stripes hangs across the top and reads exactly "TORNEIO DO MAIS FORTE". Two identical homemade barbells lie on the cobblestones, one in front of each brother; each is a steel bar with one red-and-cream can and one yellow-and-cream can.

LIGHT: Warm sunny daylight, crisp shadows of leaves and wires on the stairs, warm bounce light from the walls.

CAMERA: Locked-off camera at chest height, full-body wide shot, both brothers visible from crown to feet, background slightly out of focus. Abacaxão stands on the left, Caxinho on the right.

ACTION: Caxinho shrugs with a shameless smile and flexes a tiny biceps. Abacaxão calmly crosses his arms, serious, and delivers the news with a very small knowing smile at the end. Caxinho's smile slowly disappears.

DIALOGUE, spoken in Brazilian Portuguese, casual street tone, accurate lip sync, only the named character moves the mouth, in this exact order:
- Caxinho (higher, raspy, cheeky young male voice, sly): "Enganei. O campeão agora sou eu!"
- Abacaxão (deep, warm adult male voice, calm and serious): "Então, amanhã, o campeão enfrenta o gigante Jacão."

SOUND: light wind and distant neighborhood ambience. No narration, no on-screen subtitles.
```

### Cena 5, trecho C (cerca de 2,8 s)

```text
Vertical 9:16 video. High-end cinematic 3D animated film look, physically based rendering, detailed fruit-skin, fabric, brick and concrete textures, soft subsurface scattering on the skin, fine dust in the air, natural color. Original characters with stylized human bodies and large pineapple heads.

Only Caxinho is on screen in this shot.

CHARACTER:
CAXINHO, the younger and weaker brother: about 1.50 m tall, clearly much shorter than his brother, very skinny, thin arms and legs, yellow-gold skin. His whole head is a pineapple, a bit oversized for his thin body, greener olive-yellow diamond-patterned rind, with a short, sparse, messy crown of green leaves. Smooth yellow face set in the front of the fruit, big expressive brown eyes, thick dark-brown eyebrows, small human nose, thin expressive mouth, often a sly half-smile. Oversized red T-shirt with a large worn white number 2 on the chest, thin green bracelet on his left wrist, light-blue denim shorts with frayed hems, blue-and-white flip-flops. Friendly on the outside, envious inside.

LOCATION: A narrow cobblestone street in a Brazilian hillside neighborhood. A long, worn concrete stairway climbs in the center background. Left: a low wall with colorful abstract graffiti, exposed brick, a big banana-like plant and a rusty green barrel. Right: a brick house with peeling plaster, a barred window, a drainpipe and terracotta potted plants. Overhead wires and hanging laundry.

LIGHT: Warm sunny daylight, crisp shadows of leaves and wires on the stairs, warm bounce light from the walls.

CAMERA: Locked-off medium close-up of Caxinho alone, eye level, blurred street behind him. After he speaks, cut a little closer to his face.

ACTION: Caxinho is frozen, eyes wide open. He looks up as if imagining someone enormous, then looks to the left where his brother stands off screen, then straight at the camera, scared. Hold on his shocked face for one second.

DIALOGUE, spoken in Brazilian Portuguese, casual street tone, accurate lip sync, only the named character moves the mouth, in this exact order:
- Caxinho (higher, raspy, cheeky young male voice, surprised): "Gigante? Que gigante?"

SOUND: a short beat of silence. No narration, no on-screen subtitles.
```
