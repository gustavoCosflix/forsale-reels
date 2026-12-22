# Série "Irmãos Abacaxi": contrato de produção

Formato: TikTok vertical 1080x1920, 24 fps, H.264 + AAC. Português do Brasil, fala natural de rua, sem palavrão.
Estilo de referência: 3D tipo animação de cinema; corpo humano estilizado com cabeça de fruta grande, rosto expressivo
(olhos grandes, sobrancelhas grossas), roupa urbana, comunidade brasileira no morro (tijolo, reboco descascado, caixa d'água azul, fios,
varal, escadaria, mar ao fundo), sol dourado de fim de tarde. Câmera fixa ou quase, dois personagens de corpo inteiro conversando.
Personagens e nomes são ORIGINAIS: não copiar os personagens, a marca ou o @ do vídeo de referência. Sem armas.

## Personagens
- `abacaxao`: ABACAXÃO, irmão mais velho, o forte. ~1,90 m, muito musculoso, regata branca, jeans, bota bege, corrente dourada. Coroa de folhas alta. Generoso, protetor, ingênuo.
- `caxinho`: CAXINHO, irmão mais novo, o fraco. ~1,50 m, magrelo, camiseta larga vermelha, bermuda jeans, chinelo. Coroa pequena e bagunçada. Simpático por fora, inveja por dentro.

## Capítulo 1
Os dois querem ser o mais forte do morro. O forte treina e ajuda sempre o mais fraco. No fim, o mais fraco passa a perna nele, com gancho para o capítulo 2.
5 clipes (`cena01`..`cena05`), cada um com 12 a 15 s, total entre 62 e 75 s. Cada clipe funciona sozinho para o usuário editar.

## Cenários (`laje`, `rua`)
- `laje`: laje com academia improvisada (halter de lata com cimento, banco), caixa d'água, varal, vista do morro e mar.
- `rua`: rua com escadaria, muro grafitado, faixa "TORNEIO DO MAIS FORTE". Um mesmo cenário pode ser usado de dia ou ao entardecer.

## Interfaces entre agentes (não mudar sem avisar o coordenador)
- `capitulo-01/roteiro/roteiro.md`: para leitura humana. `capitulo-01/roteiro/roteiro.json`:
  `{"titulo":..,"cenas":[{"id":"cena01","cenario":"laje","luz":"dia|entardecer","acao":"..","falas":[{"id":"c01_f01","personagem":"abacaxao","texto":"..","emocao":"feliz|triste|bravo|malicioso|surpreso|neutro","gesto":".."}]}]}`
- `ferramentas/personagens.py`: `criar(nome, colecao=None) -> dict` com o rig: `{"raiz":obj, "armature":obj}`; `expressao(rig, emocao, frame)`;
  `boca(rig, abertura_0a1, frame)`; `piscar(rig, frame)`; `olhar(rig, x, y, frame)`; `pose(rig, nome_pose, frame)`, poses:
  `parado, bracos_cruzados, falando_a, falando_b, apontando, flexao_biceps, levantando_peso, cansado, mao_no_ombro, comemorando, caido, andando_a, andando_b`.
  Pés na origem da raiz, personagem virado para -Y, unidades em metros. Rotação da raiz em Z vira o personagem.
- `ferramentas/cenarios.py`: `criar(nome, luz) -> dict` `{"camera":obj, "marcas":{"esq":(x,y),"dir":(x,y),"centro":(x,y)}, "objetos":{..}}`; cria mundo, luzes e câmera 9:16.
- `capitulo-01/audio/<id_fala>.wav` (44,1 kHz mono), `capitulo-01/audio/tempos.json`:
  `{"cena01":{"duracao":13.2,"mix":"cena01_mix.wav","falas":[{"id":..,"personagem":..,"inicio":0.5,"fim":2.1,"boca":[abertura 0..1 a 24 fps]}]}}` e `cenaNN_mix.wav` (vozes + ambiente + efeitos + trilha original).
- `ferramentas/render.py`: monta e renderiza. Saída: `capitulo-01/cenas/cenaNN.mp4`.

## Ambiente
- Blender como módulo: `/tmp/claude-0/s/150881876499/scratchpad/venv/bin/python script.py` (`import bpy`). Sem GPU, 4 núcleos: Cycles CPU com denoise.
- Voz: `/tmp/claude-0/s/150881876499/scratchpad/venva/bin/python` (piper, scipy); vozes pt-BR em `/tmp/claude-0/s/150881876499/scratchpad/voices`.
- Referência: `/tmp/claude-0/s/150881876499/scratchpad/ref/{sheet.jpg,big.jpg,f1.png,..}`.
- Temporários só no scratchpad, em pasta própria. Nada de commit/push: o coordenador faz. A CPU é dividida: testes de imagem pequenos (360x640, até 32 amostras).
