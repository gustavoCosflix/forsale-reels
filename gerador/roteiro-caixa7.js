C=[0, 3.1, 7.4333, 9.7, 12.6333, 17.9333];const D_=[{"pal": [["Que", 0.2], ["calor", 0.28], ["é", 0.54], ["esse?", 0.74], ["Eu", 1.6], ["já", 1.68], ["estou", 1.84], ["derretendo!", 2.06]], "fim": 2.71}, {"pal": [["Aí", 0.2], ["chegou", 0.34], ["uma", 0.56], ["caixa", 0.8], ["gigante!", 1.08], ["E", 1.64], ["dessa", 2.12], ["vez,", 2.34], ["não", 2.62], ["era", 2.96], ["gatinho!", 3.16]], "fim": 3.92}, {"pal": [["Era", 0.2], ["uma", 0.34], ["piscina!", 0.48], ["Olha", 1.18], ["que", 1.38], ["linda!", 1.54]], "fim": 1.87}, {"pal": [["E", 0.2], ["vem", 0.2], ["com", 0.38], ["bomba,", 0.56], ["filtro,", 1.16], ["escada", 1.6], ["e", 2.02], ["capa!", 2.12]], "fim": 2.53}, {"pal": [["Humano,", 0.2], ["enche", 0.78], ["logo!", 0.96], ["Eu", 1.52], ["já", 1.58], ["estou", 1.72], ["de", 1.96], ["boia!", 2.08]], "fim": 2.7}];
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
const q=(i,n)=>D_[i].pal.find(p=>p[0].toLowerCase().startsWith(n))[1],ia='<div class=ia>personagem feito com IA · link de afiliado</div>',tit='<div class=tit>O FAREJA · achadinho de verão</div>';
const I_=[0, 93, 223, 291, 379],N_=538;
const cta=u=>{const k=back((u-D_[4].fim-.15)/.3);return k>0?`<div class=leg style="font-size:96px;transform:scale(${k})">O link tá<br><b>na legenda!</b></div>`:''};
const S=[0, 1, 2, 3, 4].map(i=>({h:'',cena:u=>`<div class=q><img decoding=sync src="_v/caixa7/${String(Math.max(1,Math.min(N_,I_[i]+Math.floor(u*30+1e-6)+1))).padStart(4,'0')}.jpg"></div>`,html:u=>tit+(i==4&&u>D_[4].fim+.15?cta(u):leg(i,u))+ia}));
