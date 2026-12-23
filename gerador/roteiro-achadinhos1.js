C=[0,4,14,24,34,40].map(x=>x*B);
const FOTO=n=>`produtos/${n}.jpg`,H0=640,W0=846;
// foco: [x,y,zoom,legenda], x e y de 0 a 1 na foto
const card=(u,n,bg,preco,F)=>{const pk=Math.max(0,back((u-B)/.35));const T=[0,3,6.5].map(x=>x*B);let k=0;while(k<2&&u>=T[k+1])k++;
 const e=io((u-T[k])/.55),a=F[Math.max(0,k-1)],b=F[k],m=j=>k?a[j]+(b[j]-a[j])*e:b[j],z=m(2)*(1+.012*u),q=H0*z;
 const c=(f,V)=>q>V?Math.min(0,Math.max(V-q,V/2-f*q)):(V-q)/2,o=out((u-T[k]-.15)/.35),en=out((u-.15)/.4);
 return `<div style="position:absolute;left:84px;top:700px;width:${W0}px;height:${H0}px;border-radius:36px;background:${bg};overflow:hidden;opacity:${en};transform:translateY(${(1-en)*70}px)"><img src="${FOTO(n)}" style="position:absolute;width:${q}px;height:${q}px;left:${c(m(0),W0)}px;top:${c(m(1),H0)}px"></div>`+
 `<p style="top:1372px;font-size:50px;font-weight:700;opacity:${o};transform:translateY(${(1-o)*30}px)">${b[3]}</p>`+
 `<div style="position:absolute;right:150px;top:452px;font-size:28px;font-weight:700;color:#ffb37a">Publicidade</div>`+`<div style="position:absolute;left:112px;top:1200px;background:#ff7a1a;color:#120b07;border-radius:26px;padding:16px 30px 18px;transform-origin:left bottom;transform:scale(${pk});box-shadow:0 10px 34px #0006"><div style="font-size:72px;font-weight:900;letter-spacing:-2px;line-height:1">R$ ${preco}</div><div style="font-size:26px;font-weight:750;margin-top:6px">visto em 23/12</div></div>`};
const mini=(x,n,bg,u,d)=>pop(x,215,back((u-d)/.4)||0,`<foreignObject x=-133 y=-165 width=266 height=330><div style="width:266px;height:330px;border-radius:28px;background:${bg};display:flex;align-items:center;justify-content:center;overflow:hidden"><img src="${FOTO(n)}" style="width:252px"></div></foreignObject>`);
const S=[
{fs:102,h:'Você não precisa<br>desses 3. Mas<br><b>vai querer</b>',p:'Tem achadinho de <b>R$&nbsp;28,99</b>.',a:u=>mini(133,'kit','#fffdf0',u+.4,0)+mini(423,'drone','#fff',u+.4,.12)+mini(713,'wap','#fff',u+.4,.24)},
{h:'<span style="display:block;margin-top:-16px">Kit de ferramentas</span>',tam:84,html:u=>card(u,'kit','#fffdf0','28,99',[[.5,.5,1,'Pra parar de pedir emprestado.'],[.71,.31,2,'Cada peça no seu lugar, na maleta.'],[.62,.74,1.75,'Soquetes, pontas e catraca.']])},
{h:'<span style="display:block;margin-top:-16px">Drone S101 Max</span>',tam:84,html:u=>card(u,'drone','#fff','326,92',[[.5,.5,1,'O brinquedo que a família disputa.'],[.14,.86,2.5,'Controle com tela.'],[.65,.87,2.5,'E bolsa pra levar no passeio.']])},
{h:'<span style="display:block;margin-top:-16px">Parafusadeira Wap</span>',tam:84,html:u=>card(u,'wap','#fff','129,90',[[.5,.5,1,'Montar móvel deixa de ser castigo.'],[.83,.35,1.6,'12V, sem fio.'],[.48,.55,2.1,'Maleta com brocas e pontas.']])},
{last:1,h:'Qual você <b>levaria</b>?',p:'Link no canal do WhatsApp. O preço pode mudar.'}];
