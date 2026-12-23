C=[0,5,12,19,26,33].map(x=>x*B);
const A='produtos/',f=n=>`<img decoding=sync class=f src="${A}fundo-${n}.jpg">`,veu='<div class=v></div>';
const aviso='<div style="position:absolute;right:150px;top:272px;font-size:28px;font-weight:750;text-align:right;line-height:1.35">Publicidade<br><span style="opacity:.8;font-size:24px;font-weight:600">cenário ilustrativo</span></div>';
const pos='position:absolute;';
// drone GT8 voando: hélices em movimento (transparência) + recorte por cima
const voo=(u,y,w,o='')=>`<div style="${pos}left:${540-w/2}px;top:${y+14*Math.sin(u*2.6)}px;width:${w}px;height:${w*520/1080}px;transform:rotate(${1.8*Math.sin(u*1.9)}deg);${o}"><img decoding=sync src="${A}gt8helices.png" style="left:0;top:0;width:100%"><img decoding=sync src="${A}gt8voo.png" style="left:0;top:0;width:100%;filter:brightness(1.12)"></div>`;
const ceu=(u,y,w,z=1.02)=>`<div class=cn><div style="transform-origin:540px 1300px;transform:scale(${z+.02*u})">${f('parque')}${voo(u,y,w)}</div>${veu}</div>`;
const obj=(n,x,y,w,h,k=1)=>`<div style="${pos}inset:0;opacity:${k};transform:translateY(${(1-k)*-50}px)"><div class=som style="left:${x-w*.46}px;top:${y-24}px;width:${w}px;height:46px;opacity:.75"></div><img decoding=sync src="${A+n}.png" style="left:${x-w/2}px;top:${y-h}px;width:${w}px;height:${h}px;filter:brightness(1.05) sepia(.08)"></div>`;
const faixa=(u,t0,y,t,tam=50)=>{const o=out((u-t0)/.3);return `<div style="${pos}left:84px;top:${y}px;max-width:846px;font-size:${tam}px;font-weight:750;line-height:1.22;background:#0c0704d8;border-radius:26px;padding:24px 34px;opacity:${o};transform:translateY(${(1-o)*30}px)">${t}</div>`};
const bt=(x,y,c,t,k)=>`<div style="${pos}left:${x}px;top:${y}px;width:410px;padding:32px 0;text-align:center;border-radius:28px;background:${c};color:#120b07;font-size:72px;font-weight:900;transform:scale(${Math.max(0,k)});box-shadow:0 14px 40px #0008">${t}</div>`;
const S=[
{fs:104,h:'Drone com tela<br>por R$ 428:<br><b>vale</b> ou <b style="color:#ff5a4d">cilada</b>?',cena:u=>ceu(u,850,1000),
 html:u=>bt(84,1410,G,'VALE',back((u-B)/.35))+bt(520,1410,'#ff5a4d','CILADA',back((u-1.5*B)/.35))+aviso},
{k:'PISTA 1',h:'O preço muda<br>no pagamento',tam:84,cena:u=>ceu(u+2,1040,820),
 html:u=>`<div style="${pos}left:84px;top:800px;width:846px;transform:scale(${Math.max(0,back((u-B)/.35))});background:#fff3e8;color:#120b07;border-radius:28px;padding:28px 36px;box-sizing:border-box"><div style="font-size:104px;font-weight:900;letter-spacing:-3px;line-height:1">R$ 428,45</div><div style="font-size:42px;font-weight:750;margin-top:8px">no Pix com cupom <span style="font-weight:600;font-size:32px">· visto em 23/12</span></div></div>`+
 faixa(u,3*B,1420,'Sem cupom: <b>R$ 453,99</b><br>Frete: grátis com cupom',50)+aviso},
{k:'PISTA 2',h:'Nota 4,4. Mas de<br><b>9 avaliações</b>',tam:84,cena:u=>ceu(u+4,1060,900),
 html:u=>`<div style="${pos}left:84px;top:830px;font-size:120px;line-height:1;letter-spacing:8px;text-shadow:0 6px 24px #0009">${[0,1,2,3,4].map(i=>{const k=Math.max(0,back((u-B*(.6+.35*i))/.3)),p=i<4?100:42;return `<span style="display:inline-block;transform:scale(${k});background:linear-gradient(90deg,#ffc62e ${p}%,#6b6660 ${p}%);-webkit-background-clip:text;color:transparent;text-shadow:none">★</span>`}).join('')}</div>`+
 faixa(u,3*B,1450,'22 vendidos até agora',50)+aviso},
{k:'PISTA 3',h:'O que o anúncio<br><b>mostra</b> no kit',tam:84,cena:u=>`<div class=cn><div style="transform-origin:540px 1200px;transform:scale(${1.02+.015*u})">${f('mesa')}${obj('gt8baterias',770,1150,350,250,out((u-1.5*B)/.35))}${obj('gt8pas',775,1370,370,218,out((u-3*B)/.35))}${obj('gt8controle',310,1370,460,425,out((u-.4*B)/.35))}</div>${veu}</div>`,
 html:u=>faixa(u,.6*B,1440,'Controle com tela, 2 baterias<br>e hélices extras',48)+aviso},
{last:1,btn:['VALE ou CILADA?','VALE ou CILADA?'],h:'Comenta<br>o seu <b>voto</b>',p:'O resultado sai amanhã. Segue pra ver.',cena:u=>`<div class=cn><div style="transform:scale(${1.1+.01*u});filter:blur(7px) brightness(.5)">${f('parque')}${voo(u,900,1000)}</div><div style="background:#0c070466"></div></div>`,}];
