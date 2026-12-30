C=[0, 3.1333, 6.0, 9.5667, 15.2334];const D_=[{"pal": [["Três", 0.2], ["da", 0.4], ["manhã.", 0.6], ["E", 1.18], ["ele", 1.26], ["acordado,", 1.42], ["me", 2.04], ["olhando!", 2.26]], "fim": 2.74}, {"pal": [["Eu", 0.2], ["dei", 0.28], ["a", 0.44], ["minha", 0.56], ["cama", 0.62], ["pra", 0.88], ["ele.", 1.08], ["Ele", 1.5], ["preferiu", 1.58], ["a", 2.0], ["caixa!", 2.12]], "fim": 2.46}, {"pal": [["Aí", 0.2], ["ele", 0.44], ["derrubou", 0.6], ["o", 1.08], ["vaso,", 1.18], ["e", 1.82], ["ficou", 1.94], ["olhando", 2.2], ["pra", 2.52], ["mim.", 2.72]], "fim": 3.18}, {"pal": [["Agora", 0.2], ["ele", 0.4], ["dormiu", 0.6], ["na", 0.96], ["minha", 1.08], ["pata.", 1.22], ["E", 1.76], ["eu", 2.04], ["não", 2.12], ["posso", 2.2], ["me", 2.48], ["mexer!", 2.64]], "fim": 3.07}];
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
const q=(i,n)=>D_[i].pal.find(p=>p[0].toLowerCase().startsWith(n))[1],ia='<div class=ia>personagem feito com IA</div>',tit='<div class=tit>A CAIXA MISTERIOSA · parte 3</div>';
const I_=[0, 94, 180, 287],N_=457;
const cta=u=>{const k=back((u-D_[3].fim-.15)/.3);return k>0?`<div class=leg style="font-size:96px;transform:scale(${k})">Já aconteceu<br><b>com você?</b></div>`:''};
const S=[0,1,2,3].map(i=>({h:'',cena:u=>`<div class=q><img decoding=sync src="_v/caixa3/${String(Math.max(1,Math.min(N_,I_[i]+Math.floor(u*30+1e-6)+1))).padStart(4,'0')}.jpg"></div>`,html:u=>tit+(i==3&&u>D_[3].fim+.15?cta(u):leg(i,u))+ia}));
