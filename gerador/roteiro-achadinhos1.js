C=[0,4,14,24,34,40].map(x=>x*B);
const A='produtos/',T=[0,3,6.5].map(x=>x*B),fase=u=>u>=T[2]?2:u>=T[1]?1:0;
// objeto apoiado: x = centro, y = base, w = largura; luz vem da esquerda
const obj=(n,x,y,w,h,o={})=>`<div class=som style="left:${x-w*.46}px;top:${y-24}px;width:${w}px;height:46px;opacity:.75"></div><div class=som style="left:${x-w*.3}px;top:${y-52}px;width:${w*1.15}px;height:96px;opacity:.38;filter:blur(38px)"></div>`+
 `<img decoding=sync src="${A+n}.png" style="left:${x-w/2}px;top:${y-h}px;width:${w}px;height:${h}px;filter:${o.f||'brightness(.95) sepia(.1) contrast(1.03)'};transform-origin:50% 100%;transform:${o.t||'none'}">`;
// camera: [x,y,zoom] por fase, com aproximação lenta
const cam=(u,F)=>{const k=fase(u),e=io((u-T[k])/.7),a=F[Math.max(0,k-1)],b=F[k],m=j=>k?a[j]+(b[j]-a[j])*e:b[j],z=m(2)*(1+.008*u);return `transform-origin:${m(0)}px ${m(1)}px;transform:scale(${z})`};
const fundo=n=>`<img decoding=sync class=f src="${A}fundo-${n}.jpg">`,veu='<div class=v></div>';
const legenda=(u,preco,L)=>{const k=fase(u),o=out((u-T[k]-.1)/.3),pk=Math.max(0,back((u-B)/.35));
 return `<p style="top:1390px;font-size:50px;font-weight:750;background:#0c0704d0;border-radius:26px;padding:22px 32px;width:auto;max-width:846px;opacity:${o};transform:translateY(${(1-o)*30}px)">${L[k]}</p>`+
 `<div style="position:absolute;right:150px;top:404px;background:#fff3e8;color:#120b07;border-radius:26px;padding:16px 28px;text-align:right;transform-origin:right;transform:scale(${pk})"><div style="font-size:70px;font-weight:900;letter-spacing:-2px;line-height:1">R$ ${preco}</div><div style="font-size:26px;font-weight:750;margin-top:4px">visto em 23/12</div></div>`+aviso};
const aviso='<div style="position:absolute;right:150px;top:272px;font-size:28px;font-weight:750;text-align:right;line-height:1.35">Publicidade<br><span style="opacity:.8;font-size:24px;font-weight:600">cenário ilustrativo</span></div>';
const S=[
{fs:102,h:'Você não precisa<br>desses 3. Mas<br><b>vai querer</b>',cena:u=>`<div class=cn><div style="transform-origin:540px 1200px;transform:scale(${1.02+.018*u})">${fundo('oficina')}${obj('kitmaleta',215,1235,345,379)}${obj('wap',850,1255,300,467)}${obj('dronevoo',540,1345,560,328)}</div>${veu}</div>`,
 html:u=>`<p style="top:1410px;font-size:50px;font-weight:750;background:#0c0704d0;border-radius:26px;padding:22px 32px;width:auto;max-width:846px;">Tem achadinho de <b>R$&nbsp;28,99</b>.</p>`+aviso},
{h:'Kit de ferramentas',tam:84,cena:u=>`<div class=cn><div style="${cam(u,[[540,1100,1],[540,770,1.3],[540,1340,1.12]])}">${fundo('oficina')}${obj('kitmaleta',540,1340,570,626)}</div>${veu}</div>`,
 html:u=>legenda(u,'28,99',['Pra parar de pedir emprestado.','Cada ponta no seu lugar.','Soquetes, extensões e catraca.'])},
{h:'Drone S101 Max',tam:84,cena:u=>{const k=fase(u),v=out((u-T[1])/.3);let s=`<div class=cn>`;
 if(u<T[1]+.35)s+=`<div style="transform-origin:540px 1300px;transform:scale(${1.02+.03*u})">${fundo('parque')}<img decoding=sync src="${A}dronevoo.png" style="left:${95-160*(1-out(u/1))}px;top:${735+16*Math.sin(u*2.6)-60*(1-out(u/1))}px;width:890px;transform:rotate(${2.2*Math.sin(u*1.9)}deg);filter:drop-shadow(0 20px 26px #0004) sepia(.1)"></div>`;
 if(k)s+=`<div style="opacity:${v}"><div style="position:absolute;inset:0;${cam(u,[[540,1200,1],[540,1200,1],[850,1230,1.35]])}">${fundo('mesa')}${obj('dronebolsa',800,1255,390,377)}${obj('dronectrl',345,1330,490,420)}</div></div>`;
 return s+veu+'</div>'},html:u=>legenda(u,'326,92',['O brinquedo que a família disputa.','Controle com tela.','E bolsa pra levar no passeio.'])},
{h:'Parafusadeira Wap',tam:84,cena:u=>`<div class=cn><div style="${cam(u,[[540,1150,1],[60,800,1.35],[1010,1270,1.14]])}">${fundo('sala')}${obj('wapaberta',745,1270,430,529)}${obj('wap',300,1345,375,584)}</div>${veu}</div>`,
 html:u=>legenda(u,'129,90',['Montar móvel deixa de ser castigo.','12V, sem fio.','Maleta com brocas e pontas.'])},
{last:1,h:'Qual você <b>levaria</b>?',p:'Link no canal do WhatsApp. O preço pode mudar.',cena:u=>`<div class=cn><div style="transform:scale(${1.25+.01*u});filter:blur(10px) brightness(.5)">${fundo('oficina')}${obj('kitmaleta',215,1235,345,379)}${obj('wap',850,1255,300,467)}${obj('dronevoo',540,1345,560,328)}</div><div style="background:#0c070499"></div></div>`}];
