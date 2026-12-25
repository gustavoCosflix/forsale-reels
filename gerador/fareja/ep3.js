// O Fareja, parte 3 (TikTok). C e D_ (tempos, boca, palavras) vêm de audio.py; imagens em gerador/fareja/
const css=document.createElement('style');css.textContent=`.logo,#prog,.n,#glow,h1{display:none!important}#wipe{visibility:hidden}
.q{position:absolute;inset:0;overflow:hidden;background:#2a1a12}.q img{position:absolute;inset:0;width:1080px;height:1920px}
.leg{position:absolute;left:60px;width:960px;top:290px;text-align:center;font-size:112px;font-weight:900;line-height:1.08;letter-spacing:-3px;color:#fff;-webkit-text-stroke:18px #1a0f08;paint-order:stroke fill}
.leg b{color:#ffa23d}.sel{position:absolute;font-weight:900;border-radius:24px;padding:18px 34px;box-shadow:0 12px 36px #0007;color:#120b07;background:#fff3e8;white-space:nowrap}
.tit{position:absolute;top:196px;left:0;width:1080px;text-align:center;font-size:40px;font-weight:850;color:#fff;text-shadow:0 2px 10px #000b}
.ia{position:absolute;left:60px;top:1500px;font-size:28px;font-weight:700;color:#fff;background:#0009;border-radius:14px;padding:8px 18px}`;document.head.append(css);
const leg=(i,u)=>{const P=D_[i].pal,G_=[];let g=[];for(const p of P){const n=g.concat([p]);if(g.length&&(n.map(x=>x[0]).join(' ').length>14||/[.!?:,]$/.test(g.at(-1)[0]))){G_.push(g);g=[p]}else g=n}G_.push(g);
 let k=G_.findLastIndex(x=>u>=x[0][1]);if(k<0)return'';const gg=G_[k],s=.8+.2*back((u-gg[0][1])/.18);const at=gg.findLastIndex(x=>u>=x[1]);return `<div class=leg style="transform:scale(${s})">${gg.map((x,j)=>j==at?`<b>${x[0]}</b>`:x[0]).join(' ')}</div>`};
const boca=(i,u)=>{const b=D_[i].boca,f=Math.round(u*30),g=j=>b[Math.max(0,Math.min(b.length-1,j))];return (g(f-1)+2*g(f)+g(f+1))/4};
const im=(n,o='')=>`<img decoding=sync src="fareja/${n}.jpg" style="${o}">`;
// fala: balanço da cabeça + mandíbula em 4 níveis (nome0..nome3, feitos por boca.py)
const cao=(i,u,n,z0=1.03,z=.02)=>{const m=boca(i,u),e=1.12-.12*out(u/.25),k=Math.min(3,Math.round(m*3.6));return `<div class=q><div style="position:absolute;inset:0;transform-origin:540px 1300px;transform:scale(${((z0+z*u)*e).toFixed(4)}) scaleY(${(1+.012*m).toFixed(4)}) rotate(${(.8*Math.sin(u*5.2)).toFixed(3)}deg)">${im(n+k)}</div></div>`};
const sel=(u,t0,css_,t,r=-4)=>{const k=back((u-t0)/.3);return k>0?`<div class=sel style="${css_};transform:rotate(${r}deg) scale(${k})">${t}</div>`:''};
const q=(i,n)=>D_[i].pal.find(p=>p[0].toLowerCase().startsWith(n))[1],ia='<div class=ia>personagem feito com IA</div>',tit='<div class=tit>O FAREJA · parte 3</div>';
const v='background:#ff3b30;color:#fff';
const S=[
{h:'',cena:u=>cao(0,u,'o'),html:u=>tit+leg(0,u)+ia},
{h:'',cena:u=>cao(1,u,'m'),html:u=>tit+leg(1,u)+sel(u,q(1,'frete'),'left:80px;top:1230px;font-size:60px','✅ Ver o frete',-2)+sel(u,q(1,'medidas'),'left:80px;top:1340px;font-size:60px','✅ Ler as medidas',1)+sel(u,q(1,'pressa'),'left:80px;top:1450px;font-size:60px','✅ Sem pressa',-1)},
{h:'',cena:u=>cao(2,u,'n'),html:u=>tit+leg(2,u)+sel(u,q(2,'cinquenta'),'left:80px;top:1380px;font-size:92px;'+v,'🔔 50% OFF')},
{h:'',cena:u=>cao(3,u,'d'),html:u=>tit+leg(3,u)+sel(u,q(3,'três'),'left:80px;top:1400px;font-size:80px;'+v,'⏱️ 3 segundos')},
{h:'',cena:u=>cao(4,u,'p'),html:u=>leg(4,u).replace('style="','style="top:1130px;')+sel(u,q(4,'conta'),'left:80px;top:1350px;font-size:76px;background:#ff7a1a','Conta aqui 👇',-2)+ia}];
