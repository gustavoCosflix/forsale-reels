# Gera a página (index.html), as imagens e o roteiro.md das cenas para o Google Flow.
import json, subprocess, pathlib
D=pathlib.Path(__file__).parent; Q=D.parent/'v2/quadros'
VA='voz de homem adulto, grave, calma e carinhosa, sotaque carioca'
VC='voz de rapaz, aguda, rápida e cheia de energia, sotaque carioca'
A,C='Abacaxão','Caxinho'
S=[
('O desafio','cena01_t1',[(C,'Amanhã eu acabo com você, meu irmão!'),(A,'Você, Caxinho? Nem levanta esse peso!')],
 'Na laje da favela, de dia. Primeiro o Caxinho fala bravo, apontando o dedo para o irmão e batendo o pé. Depois o Abacaxão ri de braços cruzados e responde, balançando a cabeça.'),
('A tentativa','cena01_t4',[(C,'Levanto sim! Ai, minhas costas!')],
 'O Caxinho grita "Levanto sim!", agarra a barra com as duas mãos e puxa com toda a força, tremendo. A barra é pesada demais e continua no chão o tempo todo. Ele solta, cai sentado para trás e reclama das costas fazendo careta de dor.'),
('A mão do irmão','cena01_t7',[(A,'Calma, eu te ajudo, irmão.'),(C,'Eu ainda vou ser o mais forte!')],
 'O Abacaxão se inclina, fala com carinho e estende a mão. O Caxinho segura a mão dele, levanta do chão e responde teimoso, fechando o punho.'),
('O treino','cena02_t1',[(A,'Amanhã tem o torneio. Vou te treinar!'),(C,'Mas você também compete. Por que me ajuda?')],
 'Fim de tarde na laje. O Abacaxão fala animado e mostra o peso no chão com a mão aberta. O Caxinho olha para ele desconfiado e pergunta abrindo os braços.'),
('O pedido','cena02_t4',[(A,'Porque eu sempre cuido de você.'),(C,'Então levanta cem vezes, pra eu aprender!'),(A,'Cem? Deixa comigo!')],
 'O Abacaxão fala com carinho e coloca a mão no ombro do irmão. O Caxinho junta as mãos e pede com sorriso doce e olhar esperto. O Abacaxão bate no peito, confiante, e aceita.'),
('Cem vezes','cena03_t1',[(A,'Noventa e nove... cem! Acabaram meus braços.')],
 'O Abacaxão está exausto e suado, com o peso acima da cabeça. Os braços tremem enquanto ele conta. Ele diz "cem!", abaixa o peso até o chão, solta e fica curvado, ofegante, com os braços moles.'),
('A falsa gentileza','cena03_t3',[(C,'Perfeito! Descansa, que eu arrumo os pesos.'),(A,'Você é o melhor irmão do mundo.')],
 'O Caxinho fala animado demais, batendo palmas e apontando para a saída. O Abacaxão, cansado e emocionado, sorri, responde e faz um carinho na cabeça dele.'),
('O truque','cena03_t6',[(C,'Coitado. O dele vai cheio de cimento. O meu vai vazio!')],
 'O Caxinho está sozinho e fala baixinho, como quem conta um segredo para a câmera. Ele aponta para a lata cheia de cimento, depois sacode a lata vazia na outra mão e dá uma risadinha malandra.'),
('O torneio','cena04_t1',[(C,'Chegou a hora! Um peso pra cada um.'),(A,'Boa sorte, Caxinho. Que vença o mais forte!')],
 'Manhã na escadaria do morro. O Caxinho fala abrindo os braços, animado. O Abacaxão sorri, responde e estende o punho, e os dois dão um soquinho de amizade.'),
('Não sai do chão','cena04_t4',[(A,'Que peso é esse? Não sai do chão!')],
 'O Abacaxão está agachado, com as duas mãos na barra. Ele puxa com toda a força, o corpo treme e o suor escorre, mas a barra continua parada no chão do começo ao fim. Ele fala assustado, sem soltar a barra.'),
('A vitória roubada','cena04_t5',[(C,'Olha pra mim, então! Ganhei! Sou o mais forte do morro!')],
 'O Caxinho fala convencido, ergue a barra acima da cabeça com facilidade, como se não pesasse nada, e comemora gritando e pulando com ela no alto.'),
('A descoberta','cena05_t2',[(A,'Esse peso está vazio! Você me enganou, Caxinho?')],
 'O Abacaxão, ajoelhado, pega a lata vazia, vira a lata para mostrar que não tem nada dentro e fala bravo. Depois olha para o lado, magoado, e faz a pergunta.'),
('A confissão','cena05_t3',[(C,'Enganei. O campeão agora sou eu!')],
 'O Caxinho dá de ombros, admite com sorriso debochado e depois mostra os bracinhos finos, beijando o próprio músculo.'),
('A notícia','cena05_t4',[(A,'Então, amanhã, o campeão enfrenta o gigante Jacão.')],
 'O Abacaxão está de braços cruzados na escadaria. Ele fala devagar e com calma, levanta uma sobrancelha e termina com um sorriso de canto.'),
('O gigante','cena05_t5',[(C,'Gigante? Que gigante?')],
 'O Caxinho pergunta apavorado, com as mãos tremendo ao lado do rosto. O chão treme. Uma sombra enorme cobre ele devagar. Ele olha para cima, engole seco e fica paralisado de medo até o fim.'),
]
DESC={A:'O Abacaxão é o abacaxi laranja, alto e musculoso, de regata branca e corrente dourada',
      C:'O Caxinho é o abacaxi amarelo, baixinho e magro, de camiseta vermelha com o número 2'}
out=[]
for i,(t,img,f,ac) in enumerate(S,1):
    q=[]
    [q.append(p) for p,_ in f if p not in q]
    both=len(q)==2 
    falas='\n'.join(f'{p} ({VA if p==A else VC}): "{x}"' for p,x in f)
    p=('Animação 3D de cinema, alta qualidade, iluminação realista. Use a imagem como primeiro quadro e mantenha os personagens iguais a ela.\n\n'
       +' '.join(DESC[x]+'.' for x in q)+'\n\n'+'Ação: '+ac+'\n\nFalas em português do Brasil'+(', nesta ordem' if len(f)>1 else '')+':\n'+falas+'\n\n'
       +('Só fala um de cada vez, e o outro escuta de boca fechada. ' if both else '')
       +'A boca acompanha cada palavra. Gestos naturais e expressivos. Olhos de tamanho normal. Câmera parada, sem cortes. Som ambiente baixo, sem música. Sem legendas e sem texto novo na tela.')
    n=f'cena{i:02}.jpg'
    subprocess.run(['ffmpeg','-v','error','-y','-i',Q/f'{img}.png','-q:v','2',D/'imagens'/n],check=True)
    out.append(dict(n=i,t=t,img=n,f=f,p=p))
md='# Capítulo 1 no Google Flow: 15 cenas\n\nImagem inicial de cada cena em `imagens/`. Vertical 9:16, 8 segundos.\n'
for s in out: md+=f"\n## Cena {s['n']}: {s['t']}\n\nImagem: `imagens/{s['img']}`\n\n```text\n{s['p']}\n```\n"
(D/'roteiro.md').write_text(md,encoding='utf-8')
h=(D/'modelo.html').read_text(encoding='utf-8').replace('/*DADOS*/[]',json.dumps(out,ensure_ascii=False).replace('<','\\u003c'))
(D/'index.html').write_text(h,encoding='utf-8')
for s in out: print(s['n'],s['t'],sum(len(x.split()) for _,x in s['f']),'palavras')
