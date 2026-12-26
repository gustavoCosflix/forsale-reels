// quadros do vídeo do dono em gerador/_v/ (não versionados)
C=[0,4,8,12,16,21,26].map(x=>x*B);
const F=550,q=(t,u)=>`<img decoding=sync class=f src="_v/${String(Math.max(1,Math.min(F,Math.round((t+u)*30)+1))).padStart(4,'0')}.jpg">`;
const veu='<div style="background:linear-gradient(#0c0704c8,#0c0704a0 520px,#0c070400 860px,#0c070400 1300px,#0c070470 1920px)"></div>';
const clipe=(t,z=.012)=>u=>`<div class=cn><div style="transform-origin:540px 1050px;transform:scale(${1+z*u})">${q(t,u)}</div>${veu}</div>`;
const aviso='<div style="position:absolute;right:150px;top:272px;font-size:28px;font-weight:750;text-align:right;line-height:1.35">Publicidade<br><span style="opacity:.8;font-size:24px;font-weight:600">vídeo real</span></div>';
const faixa=(u,t,t0=B)=>{const o=out((u-t0)/.3);return `<div style="position:absolute;left:84px;top:1400px;max-width:846px;font-size:50px;font-weight:750;line-height:1.22;background:#0c0704d8;border-radius:26px;padding:24px 34px;opacity:${o};transform:translateY(${(1-o)*30}px)">${t}</div>`+aviso};
const S=[
{fs:88,h:'Comprei este drone.<br><b>E tem 1 ponto fraco</b>',cena:clipe(1.2),html:u=>faixa(u,'Vou te contar qual é.')},
{k:'NO KIT',h:'Tela, bolsa e<br><b>2 baterias</b>',cena:clipe(12.1),html:u=>aviso},
{k:'GOSTEI',h:'Muito fácil de<br><b>movimentar</b>',cena:clipe(3.9),html:u=>aviso},
{k:'GOSTEI',h:'A câmera é<br><b>muito boa</b>',cena:clipe(8.2),html:u=>aviso},
{k:'PONTO FRACO',h:'Não tem retorno<br><b style="color:#ff5a4d">automático</b>',cena:clipe(14.2),html:u=>faixa(u,'Cuide da bateria e da distância.',1.5*B)},
{last:1,btn:['Segue pra ver mais','Segue pra ver mais'],h:'Mesmo assim,<br><b>recomendo</b>',p:'Ótimo custo-benefício, na minha opinião.',cena:u=>`<div class=cn><div style="transform:scale(1.12);filter:blur(9px) brightness(.55)">${q(14.6,u*.7)}</div><div style="background:#0c070466"></div></div>`,}];
document.querySelector(".logo").style.display="none";
