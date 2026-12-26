// Anúncio do Cosflix Player. C, PAL e NAV vêm de audio.py; imagens em gerador/cosflix/ (enviadas pelo dono da marca)
const css=document.createElement('style');css.textContent=`.logo,#prog,#glow,#wipe,.n,h1{display:none!important}body{background:#07040f}
.sala{position:absolute;inset:0;overflow:hidden;background:radial-gradient(900px 620px at 540px 760px,#4b1d9a,#1d0c42 55%,#0a0518 100%)}
.cam{position:absolute;inset:0;transform-origin:540px 760px}.aura{position:absolute;left:-60px;top:400px;width:1200px;height:720px;border-radius:50%;filter:blur(70px);background:linear-gradient(100deg,#38ff3a66,#8a2bff99 50%,#38ff3a55)}
.tv{position:absolute;left:30px;top:478px;width:1020px;height:574px;border:9px solid #0b0b10;border-radius:14px;background:#000;overflow:hidden;box-shadow:0 30px 70px #000c,0 0 0 2px #34303f}
.tela{position:absolute;left:0;top:0;width:1280px;height:720px;transform-origin:0 0}.tela img{position:absolute;left:0;top:0;width:1280px;height:720px}
.card{position:absolute;overflow:hidden;border-radius:16px}.card img{max-width:none}.selo img{position:absolute;max-width:none}
.movel{position:absolute;left:-60px;top:1330px;width:1200px;height:210px;background:linear-gradient(#2c1b4d,#120a22);border-top:5px solid #5b3a96;box-shadow:0 -14px 60px #6b2bff55}
.chao{position:absolute;left:0;top:1540px;width:1080px;height:380px;background:linear-gradient(#0d0719,#050309)}
.gan{position:absolute;left:0;width:1080px;top:276px;text-align:center}.gan span{display:inline-block;background:#fff;color:#130a24;font-size:56px;font-weight:850;line-height:1.12;letter-spacing:-1.5px;padding:20px 38px;border-radius:26px;transform:rotate(-1.5deg);box-shadow:0 14px 40px #0008}
.leg{position:absolute;left:50px;width:980px;top:1140px;text-align:center;font-size:80px;font-weight:900;line-height:1.08;letter-spacing:-2px;text-wrap:balance;color:#fff;-webkit-text-stroke:15px #0a0518;paint-order:stroke fill}.leg b{color:#5dff4a}
.av{position:absolute;left:0;width:1080px;top:1070px;text-align:center;font-size:33px;font-weight:700;color:#fff;text-shadow:0 2px 8px #000}
.fim{position:absolute;left:0;top:0;width:1080px;height:1920px;background:radial-gradient(circle at 540px 640px,#3a167c,#0a0518 62%)}
.zap{position:absolute;left:130px;width:820px;top:1010px;box-sizing:border-box;text-align:center;background:#1fae54;color:#fff;border-radius:80px;padding:34px 10px;white-space:nowrap;font-size:66px;font-weight:900;box-shadow:0 18px 60px #1fae5488}`;document.head.append(css);
const KT=[[76,257,236,326],[327,262,199,314],[541,263,199,313],[755,264,208,313],[980,265,228,320]];
const img=(n,o='')=>`<img decoding=sync src="cosflix/${n}.jpg" style="${o}">`,mix=(a,b,k)=>a+(b-a)*k;
const pose=t=>{ // o que a tela da TV enquadra: [centro x, centro y, zoom]
 const P=[[0,[640,360,1]],[C[1],[655,130,1.75]],[C[2],[859,420,1.9]],[C[3],[430,400,1.35]],[C[4],[640,360,1]],[C[5],[859,420,1.5]]];
 let k=P.findLastIndex(p=>t>=p[0]);if(!k)return P[0][1];const e=io((t-P[k][0])/.55);return P[k][1].map((v,j)=>mix(P[k-1][1][j],v,e))};
const tela=t=>{const [cx,cy,z]=pose(t),e=1002/1280*z,w=501/e,h=278/e;const x=Math.max(w,Math.min(1280-w,cx)),y=Math.max(h,Math.min(720-h,cy));
 const k=NAV.findLastIndex(n=>t>=n[0]),a=NAV[k][1],p=back((t-NAV[k][0])/.25),[X,Y,W_,H_]=KT[a];let H=img('home');
 if(a)H+=`<div class=card style="left:56px;top:238px;width:266px;height:364px;-webkit-mask:radial-gradient(#000 72%,#0000);filter:grayscale(1) brightness(.55) sepia(1) hue-rotate(215deg) saturate(2.4)">${img('home','left:-56px;top:-238px')}</div>`;
 H+=`<div class=card style="left:${X}px;top:${Y}px;width:${W_}px;height:${H_}px;transform:scale(${mix(1,1.07,p)});box-shadow:0 0 0 5px #5dff4a,0 0 38px 8px #46ff3caa">${img('home',`left:${-X}px;top:${-Y}px`)}</div>`;
 return `<div class=tela style="transform:translate(${501-x*e}px,${278-y*e}px) scale(${e})">${H}</div>`};
const controle=t=>{const k=NAV.findLastIndex(n=>t>=n[0]),d=cl(1-(t-NAV[k][0])/.22)*(k>0);let b='';for(let r=0;r<3;r++)for(let c=0;c<3;c++)b+=`<circle cx="${70+c*50}" cy="${330+r*50}" r="15" fill="#3a3352"/>`;
 return `<svg width=240 height=640 viewBox="0 0 240 640" style="left:420px;top:${1440+d*7}px;transform:rotate(7deg);filter:drop-shadow(0 26px 40px #000)"><rect x="6" y="6" width="228" height="700" rx="58" fill="#171223" stroke="#5a4a86" stroke-width="5"/><circle cx="62" cy="62" r="17" fill="#ff3b52"/><circle cx="120" cy="190" r="86" fill="#2a2340"/><circle cx="120" cy="190" r="86" fill="none" stroke="#5dff4a" stroke-width="${3+8*d}" opacity="${.35+.65*d}"/><circle cx="120" cy="190" r="34" fill="${d>.05?'#5dff4a':'#4a3f6e'}"/><path d="M120 118l12 15h-24zM120 262l12-15h-24zM48 190l15-12v24zM192 190l-15-12v24z" fill="#cfc4f2"/>${b}</svg>`};
const sala=t=>`<div class=sala><div class=cam style="transform:scale(${(1+.05*t/C[S.length]).toFixed(4)})"><div class=aura style="opacity:${.8+.2*Math.sin(t*1.7)}"></div><div class=movel></div><div class=chao></div><div class=tv>${tela(t)}</div></div>${controle(t)}</div>`;
const leg=(i,u)=>{const G_=[];let g=[];for(const p of PAL[i]){const n=g.concat([p]);if(g.length&&(n.map(x=>x[0]).join(' ').length>46||/[.!?:]$/.test(g.at(-1)[0]))){G_.push(g);g=[p]}else g=n}G_.push(g);
 const k=G_.findLastIndex(x=>u>=x[0][1]);if(k<0)return'';const a=G_[k].findLastIndex(x=>u>=x[1]);return `<div class=leg style="transform:scale(${.85+.15*back((u-G_[k][0][1])/.18)})">${G_[k].map((x,j)=>j==a?`<b>${x[0]}</b>`:x[0]).join(' ')}</div>`};
const gan='<div class=gan><span>Sua lista merece<br>um player bonito 👀</span></div>',av='<div class=av>App player: não inclui canais, filmes ou séries</div>';
const fim=u=>{const k=back(u/.4),z=back((u-.6)/.35),p=1+.035*Math.sin(u*7),d=16*Math.abs(Math.sin(u*4));return `<div class=fim ></div>
<div class=selo style="position:absolute;left:290px;top:290px;width:500px;height:500px;border-radius:50%;overflow:hidden;transform:scale(${k});box-shadow:0 0 0 8px #5dff4a,0 0 90px #46ff3c88">${img('logo','left:-116px;top:-54px;width:733px')}</div>
<div style="position:absolute;left:0;width:1080px;top:835px;text-align:center;font-size:88px;font-weight:900;letter-spacing:-2px">Cosflix <span style="color:#5dff4a">Player</span></div>
<div class=zap style="transform:scale(${Math.max(0,z)*p})">Chama no WhatsApp</div><div class=av style="top:1190px">App player: não inclui canais, filmes ou séries</div><div style="position:absolute;left:0;width:1080px;text-align:center;top:${1255+d}px;font-size:110px;opacity:${cl(z)}">👇</div>`};
const S=PAL.map((_,i)=>i<PAL.length-1?{h:'',cena:u=>sala(C[i]+u),html:u=>gan+av+leg(i,u)}:{h:'',cena:u=>sala(C[i]+u),html:fim});
