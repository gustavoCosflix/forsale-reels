C=[0, 3.4333, 6.6333, 9.7333, 15.4];const D_=[{"pal": [["Chegaram", 0.2], ["as", 0.7], ["minhas", 0.82], ["compras!", 1.12], ["Mas", 1.76], ["tem", 1.86], ["uma", 2.06], ["caixa", 2.2], ["a", 2.54], ["mais.", 2.66]], "fim": 3.02}, {"pal": [["Essa", 0.2], ["aqui", 0.42], ["não", 0.64], ["tem", 0.76], ["nome.", 0.94], ["E", 1.26], ["tem", 1.78], ["um", 1.96], ["cheiro", 2.04], ["estranho.", 2.32]], "fim": 2.8}, {"pal": [["Eu", 0.2], ["não", 0.32], ["queria", 0.44], ["abrir.", 0.72], ["Mas", 1.28], ["aí,", 1.44], ["ela", 2.02], ["se", 2.18], ["mexeu!", 2.36]], "fim": 2.71}, {"pal": [["Eu", 0.2], ["abri", 0.32], ["bem", 0.6], ["devagarinho.", 0.86], ["E", 1.52], ["dois", 1.94], ["olhos", 2.18], ["olharam", 2.56], ["pra", 3.06], ["mim.", 3.2]], "fim": 3.66}];
// A caixa misteriosa; gerado por gerador/fareja-video/caixa/montar.py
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
const q=(i,n)=>D_[i].pal.find(p=>p[0].toLowerCase().startsWith(n))[1],ia='<div class=ia>personagem feito com IA</div>',tit='<div class=tit>A CAIXA MISTERIOSA · parte 1</div>';
const I_=[0, 103, 199, 292],N_=462;
const cta=u=>{const k=back((u-D_[3].fim-.15)/.3);return k>0?`<div class=leg style="font-size:104px;transform:scale(${k})">Parte 2<br><b>hoje à noite</b></div>`:''};
const S=[0,1,2,3].map(i=>({h:'',cena:u=>`<div class=q><img decoding=sync src="_v/caixa1/${String(Math.max(1,Math.min(N_,I_[i]+Math.floor(u*30+1e-6)+1))).padStart(4,'0')}.jpg"></div>`,html:u=>tit+(i==3&&u>D_[3].fim+.15?cta(u):leg(i,u))+ia}));
