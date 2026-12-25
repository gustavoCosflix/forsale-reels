// O Fareja, parte 2 (TikTok). C e D_ (tempos, boca, palavras) vêm de audio.py; imagens em gerador/fareja/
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
const q=(i,n)=>D_[i].pal.find(p=>p[0].toLowerCase().startsWith(n))[1],ia='<div class=ia>personagem feito com IA</div>',tit='<div class=tit>O FAREJA · especial de Natal</div>';
// cena da foto do anúncio: moldura de celular com zoom lento
const foto=u=>`<div class=q style="background:#ff7a1a"><img decoding=sync src="fareja/a0.jpg" style="filter:blur(26px) brightness(.55);transform:scale(1.1)"><div style="position:absolute;left:110px;top:480px;width:860px;height:960px;border-radius:52px;overflow:hidden;border:16px solid #fff;box-sizing:border-box;box-shadow:0 30px 80px #000a;transform:rotate(${(-2+1.2*u/4).toFixed(3)}deg) scale(${(.7+.3*back(u/.35)).toFixed(4)})"><img decoding=sync src="fareja/h0.jpg" style="left:-126px;top:-520px;transform-origin:540px 1000px;transform:scale(${(1+.05*u).toFixed(4)})"></div></div>`;
// pisca-pisca e neve (tudo calculado a partir do tempo, sem sorteio)
const nat=(i,u)=>{const t=C[i]+u;let h='';for(let k=0;k<13;k++){const x=k*90,y=40+46*Math.sin(Math.PI*(k%4)/4),c=['#ff3b30','#ffd23d','#35d06a','#4aa8ff'][k%4],on=(Math.floor(t*3)+k)%2;h+=`<div style="position:absolute;left:${x-14}px;top:${y}px;width:28px;height:40px;border-radius:50%;background:${c};opacity:${on?1:.5};box-shadow:0 0 ${on?34:6}px ${c}"></div>`}
for(let k=0;k<34;k++){const r=5+k*7%9,y=(k*271+t*(90+k*37%90))%1980-30,x=(k*397)%1080+26*Math.sin(t*1.3+k);h+=`<div style="position:absolute;left:${x.toFixed(1)}px;top:${y.toFixed(1)}px;width:${r}px;height:${r}px;border-radius:50%;background:#fff;opacity:.6"></div>`}return h+tit};
const S=[
{h:'',cena:u=>cao(0,u,'i'),html:u=>nat(0,u)+leg(0,u)+ia},
{h:'',cena:u=>cao(1,u,'g'),html:u=>nat(1,u)+leg(1,u)+sel(u,q(1,'vinte'),'left:80px;top:1360px;font-size:92px;background:#ff3b30;color:#fff','R$ 20')},
{h:'',cena:foto,html:u=>nat(2,u)+leg(2,u)+sel(u,q(2,'varanda'),'left:80px;top:1330px;font-size:66px','✅ Varanda',-3)+sel(u,q(2,'telhado'),'left:80px;top:1440px;font-size:66px','✅ Telhado',2)+sel(u,q(2,'jardim'),'left:500px;top:1385px;font-size:66px','✅ Jardim',-2)},
{h:'',cena:u=>cao(3,u,'j'),html:u=>nat(3,u)+leg(3,u)+sel(u,q(3,'sete'),'left:80px;top:1400px;font-size:92px;background:#ff3b30;color:#fff','📏 7 cm')},
{h:'',cena:u=>cao(4,u,'k'),html:u=>nat(4,u).replace(tit,'')+leg(4,u).replace('style="','style="top:1130px;')+sel(u,q(4,'conta'),'left:80px;top:1350px;font-size:76px;background:#ff7a1a','Conta aqui 👇',-2)+ia}];
