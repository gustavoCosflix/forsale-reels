const S=[
{h:'5 checagens antes de clicar em <b>comprar</b>',p:'A número 4 é um direito seu.',a:u=>{
 const m=out((u-.1)/1.1);let s=`<rect x=0 y=40 width=520 height=170 rx=34 fill="${O}"/>`+tx(260,148,72,'#120b07','Comprar','middle');
 for(let i=0;i<5;i++){const k=back((u-.7-i*B/2)/.3);s+=`<circle cx="${60+i*150}" cy=330 r=50 fill="${K}" stroke="#5a3a28" stroke-width=6 />`+(k>0?pop(60+i*150,330,k,`<circle r=53 fill="${O}"/>`+check('#120b07')):'')}
 return s+`<g transform="translate(${800-340*m} ${330-190*m}) scale(1.5)"><path d="M0 0L0 78L20 60L34 92L50 85L36 54L62 52Z" fill="#fff" stroke="#120b07" stroke-width=6 stroke-linejoin=round /></g>`}},
{h:'Compare o<br><b>preço final</b>',p:'Produto + frete − cupom.',a:u=>{
 const L=[['Produto','R$ 49'],['Frete','+ R$ 25'],['Cupom','− R$ 10']];let s=`<rect width=846 height=430 rx=28 fill="${K}"/>`+tx(44,56,26,'#ffb37a','EXEMPLO');
 L.forEach((l,i)=>{const o=out((u-B-i*B/2)/.3);s+=tx(44,122+i*66,46,W,l[0],'start',o)+tx(802,122+i*66,46,W,l[1],'end',o)});
 const v=Math.round(64*out((u-2.5*B)/.7)),o=cl((u-2.5*B)/.2);
 return s+`<path d="M44 290H802" stroke="#6b4a36" stroke-width=5 stroke-dasharray="14 12"/>`+tx(44,382,56,O,'Preço final','start',o)+tx(802,388,86,O,'R$ '+v,'end',o)}},
{h:'Leia avaliações<br>de <b>3 estrelas</b>',p:'Costumam contar o lado bom e o ruim.',a:u=>{let s='';
 for(let i=0;i<5;i++){const on=i<3?back((u-B-i*B/2)/.3):0;s+=pop(75+i*170,75,1,star(K,'#6b4a36'))+(on>0?pop(75+i*170,75,on,star(O,O)):'')}
 const a=back((u-3*B)/.35),b=back((u-3.5*B)/.35);
 const bal=(c,g,t)=>`<rect x=-205 y=-95 width=410 height=190 rx=28 fill="${K}"/><path d="M-150 90L-150 130L-100 90Z" fill="${K}"/><circle cx=-130 cy=0 r=42 fill="${c}"/>`+tx(-130,22,64,'#120b07',g,'middle')+tx(-65,17,46,W,t);
 return s+pop(205,290,a,bal(G,'+','Lado bom'))+pop(641,290,b,bal(R,'−','Lado ruim'))}},
{h:'Anote o<br>preço <b>hoje</b>',p:'Confira de novo antes da próxima promoção.',a:u=>{const f=out((u-3*B)/.5),n='R$ 89'.slice(0,Math.floor(cl((u-B)/.9)*5));
 return `<rect width=400 height=400 rx=28 fill="${W}"/><rect width=400 height=92 rx=28 fill="${O}"/><rect y=50 width=400 height=42 fill="${O}"/>`+tx(200,64,44,'#120b07','HOJE','middle')+tx(200,255,92,'#120b07',n,'middle')+`<path d="M60 310H340M60 350H240" stroke="#dcc9ba" stroke-width=10 stroke-linecap=round />`+
 `<path d="M425 200H${425+55*f}" stroke="${O}" stroke-width=12 stroke-linecap=round opacity="${f}"/>`+
 `<g opacity="${f}" transform="translate(${60*(1-f)} 0)"><rect x=500 width=346 height=400 rx=28 fill="${K}" stroke="${O}" stroke-width=8 />`+tx(673,68,34,'#ffb37a','NA PROMOÇÃO','middle')+tx(673,240,130,O,'?','middle')+tx(673,335,36,W,'Baixou mesmo?','middle')+'</g>'}},
{h:'Você tem <b>7&nbsp;dias</b> pra desistir',p:'Compra online: conta do recebimento. Art. 49 do CDC.',a:u=>{let s='';
 for(let i=0;i<7;i++){const k=back((u-B-i*B/4)/.28);s+=pop(53+i*123,60,1,`<rect x=-50 y=-55 width=100 height=110 rx=20 fill="${K}"/>`+tx(0,20,54,'#8a6a56',i+1,'middle'))+(k>0?pop(53+i*123,60,k,`<rect x=-50 y=-55 width=100 height=110 rx=20 fill="${O}"/>`+tx(0,20,54,'#120b07',i+1,'middle')):'')}
 const q=out((u-3*B)/.7);
 return s+`<g transform="translate(${150+90*Math.sin(q*Math.PI)} 0)"><path d="M0 215L130 175L260 215V375L130 418L0 375Z" fill="#c98a55"/><path d="M0 215L130 255L260 215L130 175Z" fill="#e3aa77"/><path d="M130 255V418" stroke="#8d5a31" stroke-width=6 /></g>`+
 `<g opacity="${q}" transform="translate(${70*(1-q)} 0)"><path d="M820 350H500M570 280L500 350L570 420" fill="none" stroke="${O}" stroke-width=24 stroke-linecap=round stroke-linejoin=round /></g>`+tx(690,236,54,W,'Devolver','middle',q)}},
{red:1,h:'Nunca pague <b>fora do app</b>',p:'Vendedor pediu Pix por mensagem? Não pague.',a:u=>{const a=back((u-B)/.35),x=back((u-2.5*B)/.3),g=back((u-3.5*B)/.35);
 return `<rect x=0 y=-10 width=846 height=440 rx=44 fill="${K}"/><circle cx=66 cy=54 r=30 fill="#6b4a36"/>`+tx(116,68,38,W,'Vendedor')+
 pop(60,240,a,`<rect x=0 y=-120 width=560 height=190 rx=32 fill="${W}"/><path d="M0 40L0 100L60 60Z" fill="${W}"/>`+tx(36,-45,44,'#120b07','Faz um Pix por fora')+tx(36,20,44,'#120b07','que sai mais barato?'))+
 pop(620,140,x,`<circle r=66 fill="${R}"/><path d="M-26 -26L26 26M26 -26L-26 26" stroke="#fff" stroke-width=15 stroke-linecap=round />`)+
 pop(500,366,g,`<rect x=-300 y=-46 width=600 height=92 rx=46 fill="${G}"/><g transform="translate(-245 0)">${check('#0b2413')}</g>`+tx(-205,14,38,'#0b2413','Pague só dentro do app'))}},
{last:1,h:'Salva pra <b>próxima compra</b>',p:'Achadinhos no canal grátis do WhatsApp.'}];
