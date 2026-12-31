C=[0, 2.8333, 5.8666, 8.7999, 14.4666];const D_=[{"pal": [["Eu", 0.2], ["comprei", 0.32], ["uma", 0.68], ["cama,", 0.82], ["e", 1.14], ["veio", 1.46], ["desse", 1.68], ["tamanho!", 1.96]], "fim": 2.43}, {"pal": [["Dica", 0.2], ["número", 0.36], ["um:", 0.56], ["veja", 1.02], ["a", 1.42], ["medida", 1.5], ["em", 1.7], ["centímetros.", 1.86]], "fim": 2.64}, {"pal": [["Dica", 0.2], ["número", 0.36], ["dois:", 0.54], ["soma", 1.28], ["o", 1.66], ["preço", 1.66], ["com", 1.86], ["o", 1.97], ["frete.", 2.08]], "fim": 2.54}, {"pal": [["Dica", 0.2], ["número", 0.36], ["três:", 0.56], ["olhe", 1.34], ["as", 1.7], ["fotos", 1.82], ["de", 2.08], ["quem", 2.3], ["já", 2.46], ["comprou.", 2.6]], "fim": 3.06}];
// A caixa misteriosa; gerado por gerador/fareja-video/caixa/montar.py
const css=document.createElement('style');css.textContent=`.logo,#prog,.n,#glow,h1{display:none!important}#wipe{visibility:hidden}
.q{position:absolute;inset:0;overflow:hidden;background:#2a1a12}.q img{position:absolute;inset:0;width:1080px;height:1920px}
.leg{position:absolute;left:60px;width:960px;top:264px;text-align:center;font-size:112px;font-weight:900;line-height:1.08;letter-spacing:-3px;color:#fff;-webkit-text-stroke:18px #1a0f08;paint-order:stroke fill}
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
const q=(i,n)=>D_[i].pal.find(p=>p[0].toLowerCase().startsWith(n))[1],ia='',tit='<div class=tit>O FAREJA · 3 dicas</div>';
const I_=[0, 85, 176, 264],N_=434;
const cta=u=>{const k=back((u-D_[3].fim-.15)/.3);return k>0?`<div class=leg style="font-size:96px;transform:scale(${k})"><b>Salva esse vídeo!</b></div>`:''};
const S=[0, 1, 2, 3].map(i=>({h:'',cena:u=>`<div class=q><img decoding=sync src="_v/caixa9/${String(Math.max(1,Math.min(N_,I_[i]+Math.floor(u*30+1e-6)+1))).padStart(4,'0')}.jpg"></div>`,html:u=>tit+(i==3&&u>D_[3].fim+.15?cta(u):leg(i,u))+ia}));
