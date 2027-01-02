C=[0, 2.4, 4.266666666666667, 6.666666666666666, 9.366666666666667, 11.100000000000001, 12.666666666666668, 17.3];const PAL=[[["Ninguém", 0.35], ["te", 0.71], ["contou,", 0.85], ["mas", 1.29], ["eu", 1.48], ["te", 1.63], ["conto!", 1.77]], [["Olha", 0.12], ["esse", 0.35], ["canal", 0.59], ["de", 0.87], ["achadinhos!", 1.02]], [["Eu", 0.12], ["procuro", 0.28], ["as", 0.65], ["ofertas", 0.81], ["e", 1.18], ["mando", 1.29], ["tudo", 1.58], ["aqui.", 1.83]], [["Tem", 0.12], ["ferramenta,", 0.34], ["piscina", 1.04], ["e", 1.45], ["coisa", 1.57], ["pra", 1.88], ["casa.", 2.1]], [["Eu", 0.12], ["já", 0.25], ["mando", 0.38], ["com", 0.61], ["o", 0.78], ["link", 0.87], ["da", 1.07], ["loja.", 1.2]], [["E", 0.12], ["o", 0.25], ["canal", 0.37], ["é", 0.7], ["grátis!", 0.83]], [["Quer", 0.12], ["receber?", 0.41], ["Toca", 1.12], ["no", 1.41], ["botão", 1.6], ["aqui", 1.94], ["embaixo!", 2.23]]];
// "Ninguém te contou" (anúncio do canal do WhatsApp). C e PAL vêm de audio.py. Sem preço: as ofertas mudam.
const css=document.createElement('style');css.textContent=`.logo,#prog,#glow,#wipe,.n,h1{display:none!important}
.bg{position:absolute;inset:-60px;overflow:hidden}.bg img{position:absolute;width:1200px;height:2040px;filter:blur(9px) brightness(.42) sepia(.55) saturate(1.5)}
.luz{position:absolute;inset:0;background:radial-gradient(620px 700px at 900px 620px,#ff8a2a66,#ff8a2a00),linear-gradient(#0000 55%,#0009)}
.cel{position:absolute;left:215px;top:478px;width:650px;height:1290px;border-radius:78px;background:#17130f;padding:16px;box-shadow:0 50px 90px #000c,0 0 0 3px #57493d;transform-origin:540px 700px}
.vis{position:relative;width:618px;height:1258px;border-radius:64px;overflow:hidden;background:#f3e7db}
.cab{position:absolute;left:0;top:0;width:100%;height:140px;background:#1a110b;display:flex;align-items:center;gap:18px;padding:34px 26px 0;z-index:2}
.av{width:78px;height:78px;border-radius:50%;background:#ff7a1a;color:#120b07;font-weight:900;font-style:italic;font-size:38px;display:flex;align-items:center;justify-content:center}
.cab b{display:block;color:#fff;font-size:33px;font-weight:850}.cab small{color:#ffcfa8;font-size:23px;font-weight:600}
.seg{margin-left:auto;border-radius:40px;padding:12px 24px;font-size:26px;font-weight:850}
.msg{position:absolute;left:28px;width:562px;background:#fff;border-radius:30px;color:#1a110b;box-shadow:0 6px 18px #0002;overflow:hidden}
.ft{height:390px;display:flex;align-items:center;justify-content:center;background:#fff}.ft img{max-width:88%;max-height:360px}
.tx{padding:6px 26px 22px;font-size:33px;font-weight:850}.tx i{display:block;font-style:normal;color:#d85a00;font-size:28px;font-weight:800;margin-top:6px}
.gan{position:absolute;left:0;width:1080px;top:270px;text-align:center}.gan span{display:inline-block;background:#fff;color:#1a110b;font-size:58px;font-weight:850;line-height:1.12;letter-spacing:-1.5px;padding:20px 38px;border-radius:26px;transform:rotate(-1.5deg);box-shadow:0 14px 40px #0008}
.pub{position:absolute;top:212px;width:1080px;text-align:center;font-size:27px;font-weight:700;color:#fffc}
.leg{position:absolute;left:60px;width:960px;top:1330px;text-align:center;font-size:80px;font-weight:900;line-height:1.06;letter-spacing:-2px;text-wrap:balance;color:#fff;-webkit-text-stroke:17px #120b07;paint-order:stroke fill}.leg b{color:#ffd23d}
.bot{position:absolute;left:120px;width:840px;top:960px;text-align:center;background:#1fae54;color:#fff;border-radius:90px;padding:38px 0;font-size:72px;font-weight:900;box-shadow:0 20px 60px #0009}`;document.head.append(css);
const P=[['produtos/kitmaleta.png','Kit de ferramentas',0,-1],['produtos/wapaberta.png','Parafusadeira Wap 12V',2,0],['conto/piscina.png','Piscina Bestway',3,.95]],ALT=530;
const ini=i=>C[P[i][2]]+P[i][3];
const celular=t=>{let n=-1,H='';P.forEach((p,i)=>{if(t>=ini(i))n=i});
 const rol=n<0?0:(n-1+io((t-ini(n))/.45)*1);// quantas mensagens já subiram
 P.forEach((p,i)=>{if(i>n)return;const y=170+(i-Math.max(0,rol))*ALT,k=back((t-ini(i))/.4);
  H+=`<div class=msg style="top:${y}px;transform-origin:0 100%;transform:scale(${.8+.2*k});opacity:${cl((t-ini(i))/.15)}"><div class=ft><img decoding=sync src="${p[0]}"></div><div class=tx>${p[1]}<i>🔗 Ver na loja</i></div></div>`});
 const s=t>=C[5]+.35,k=s?back((t-C[5]-.35)/.35):1;
 return `<div class=vis><div class=cab><div class=av>FS</div><div><b>ForSale</b><small>Canal · Achadinhos</small></div><div class=seg style="transform:scale(${s?.7+.3*k:1});${s?'background:#fff3e8;color:#1a110b">Seguindo ✓':'background:#2ed573;color:#08240f">Seguir'}</div></div>${H}</div>`};
const sala=t=>{const z=1+.045*t/C[S.length],e=1.1-.1*out(t/.5);return `<div class=bg><img decoding=sync src="produtos/fundo-sala.jpg" style="transform:scale(${z*1.05})"></div><div class=luz></div><div class=cel style="transform:rotate(${(1.6*Math.sin(t*.9)-1).toFixed(3)}deg) translateY(${(7*Math.sin(t*1.5)).toFixed(2)}px) scale(${(z*e).toFixed(4)})">${celular(t)}</div>`};
const leg=(i,u)=>{const G_=[];let g=[];for(const p of PAL[i]){const n=g.concat([p]);if(g.length&&(n.map(x=>x[0]).join(' ').length>42||/[.!?:]$/.test(g.at(-1)[0]))){G_.push(g);g=[p]}else g=n}G_.push(g);
 const k=G_.findLastIndex(x=>u>=x[0][1]);if(k<0)return'';const a=G_[k].findLastIndex(x=>u>=x[1]);return `<div class=leg style="transform:scale(${.85+.15*back((u-G_[k][0][1])/.18)})">${G_[k].map((x,j)=>j==a?`<b>${x[0]}</b>`:x[0]).join(' ')}</div>`};
const topo='<div class=pub>Publicidade · links de afiliado · tela ilustrativa</div><div class=gan><span>Ninguém te contou,<br>mas eu te conto 🤫</span></div>';
const fim=u=>{const k=back(u/.35),p=1+.035*Math.sin(u*7),d=18*Math.abs(Math.sin(u*4));return `<div style="position:absolute;inset:0;background:radial-gradient(circle at 540px 760px,#5a2a0a,#120b07 65%)"></div>${topo}
<div style="position:absolute;left:0;width:1080px;top:570px;text-align:center;font-weight:900;font-style:italic;font-size:150px;letter-spacing:-5px;transform:scale(${k})">For<span style="color:#ff7a1a">Sale</span></div><div style="position:absolute;left:0;width:1080px;top:770px;text-align:center;font-size:52px;font-weight:750">Canal grátis de achadinhos</div>
<div class=bot style="transform:scale(${Math.max(0,back((u-.3)/.35))*p})">Entrar no canal</div><div style="position:absolute;left:0;width:1080px;text-align:center;top:${1150+d}px;font-size:120px">👇</div>`};
const S=PAL.map((_,i)=>i<PAL.length-1?{h:'',cena:u=>sala(C[i]+u),html:u=>topo+leg(i,u)}:{h:'',cena:()=>'<i></i>',html:u=>fim(u)+leg(i,u)});
