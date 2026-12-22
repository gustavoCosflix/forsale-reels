const recibo=(u,L,tot)=>{let s=`<rect width=846 height=430 rx=28 fill="${K}"/>`+tx(44,60,28,'#ffb37a','EXEMPLO');
 L.forEach((l,i)=>{const o=out((u-B-i*B)/.3);s+=tx(44,142+i*76,52,W,l[0],'start',o)+tx(802,142+i*76,52,l[2]||W,l[1],'end',o)});
 const v=Math.round(tot*out((u-3*B)/.6)),o=cl((u-3*B)/.2);
 return s+`<path d="M44 262H802" stroke="#6b4a36" stroke-width=5 stroke-dasharray="14 12"/>`+tx(44,372,58,O,'Total','start',o)+tx(802,382,108,O,'R$ '+v,'end',o)};
const S=[
{fs:106,h:'Esse “50%&nbsp;OFF”<br>pode sair<br><b>mais caro</b>',p:'Confira a conta antes de pagar.',a:u=>{const g=6*Math.sin(u*Math.PI/B)*Math.exp(-u*.6),k=back((u-2*B)/.35);
 return `<g transform="rotate(${-5+g} 60 200)"><path d="M0 200L95 70H560a34 34 0 0 1 34 34V296a34 34 0 0 1 -34 34H95Z" fill="${O}"/><circle cx=88 cy=200 r=22 fill="#120b07"/>`+tx(352,230,86,'#120b07','50% OFF','middle')+'</g>'+
 pop(660,310,k,`<g transform="rotate(5)"><rect x=-185 y=-70 width=370 height=140 rx=30 fill="${W}"/>`+tx(0,24,68,'#120b07','+ frete','middle')+'</g>')}},
{k:'A OFERTA',h:'Você vê<br>a <b>oferta</b>',p:'“Faltam 3 minutos!”<br>O dedo já vai no botão.',a:u=>{const m=out((u-2*B)/1),t=179-Math.floor(u*1.0),z=1+.03*Math.max(0,Math.sin(u/B*Math.PI*2));
 return `<rect width=846 height=430 rx=28 fill="${K}"/><rect x=36 y=40 width=270 height=350 rx=24 fill="#3d2a1f"/><path d="M106 180H236L250 320H92Z" fill="${O}"/><path d="M135 200V160a36 36 0 0 1 72 0V200" fill="none" stroke="${W}" stroke-width=13 stroke-linecap=round />`+
 tx(346,92,38,'#ffb37a','Termina em')+pop(346,178,z,tx(0,0,92,R,'0'+Math.floor(t/60)+':'+String(t%60).padStart(2,'0')))+tx(346,252,56,W,'R$ 49')+
 `<rect x=346 y=290 width=440 height=100 rx=24 fill="${O}"/>`+tx(566,358,50,'#120b07','Comprar','middle')+
 `<g transform="translate(${840-130*m} ${470-120*m}) scale(1.4)"><path d="M0 0L0 78L20 60L34 92L50 85L36 54L62 52Z" fill="#fff" stroke="#120b07" stroke-width=6 stroke-linejoin=round /></g>`}},
{k:'LOJA A',h:'Com “50%&nbsp;OFF”.<br><b>Aí vem o frete</b>',p:'O desconto aparece grande. O frete, só no fim.',a:u=>recibo(u,[['Produto','R$ 49'],['Frete','+ R$ 25','#ff6b61']],74)},
{k:'LOJA B',h:'Sem desconto.<br><b>Frete grátis</b>',p:'Nada piscando. Nenhum cronômetro.',a:u=>recibo(u,[['Produto','R$ 62'],['Frete','grátis',G]],62)},
{k:'A CONTA',h:'A loja B custou<br><b>R$&nbsp;12 a menos</b>',p:'Mesmo produto, preço final diferente.',a:u=>{const a=out((u-B)/.6),b=out((u-1.5*B)/.6),k=back((u-3*B)/.35);
 const bar=(y,n,v,g,c)=>tx(0,y+76,46,W,n)+`<rect x=180 y=${y} width=${Math.max(1,v*7.6*g)} height=116 rx=22 fill="${c}"/>`+tx(210,y+78,60,'#120b07','R$ '+v,'start',cl(g*2-1));
 return tx(0,34,28,'#ffb37a','EXEMPLO')+bar(66,'Loja A',74,a,'#a98b78')+bar(216,'Loja B',62,b,O)+pop(740,274,k,`<circle r=52 fill="${G}"/>`+check('#0b2413'))}},
{k:'A REGRA',h:'Compare só<br>o <b>preço final</b>',p:'Vale pra qualquer loja, em qualquer promoção.',a:u=>{let s='';
 [['Produto',0,250,W],['+ Frete',275,270,W],['− Cupom',570,276,W]].forEach((x,i)=>{const k=back((u-B-i*B/2)/.3);s+=pop(x[1]+x[2]/2,80,k,`<rect x=${-x[2]/2} y=-65 width=${x[2]} height=130 rx=26 fill="${K}" stroke="#6b4a36" stroke-width=5 />`+tx(0,17,48,x[3],x[0],'middle'))});
 return s+pop(423,300,back((u-3*B)/.35),`<rect x=-423 y=-95 width=846 height=190 rx=32 fill="${O}"/>`+tx(0,30,88,'#120b07','= Preço final','middle'))}},
{last:1,h:'Salva pra <b>próxima compra</b>',p:'Achadinhos no canal grátis do WhatsApp.'}];
