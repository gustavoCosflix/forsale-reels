// uso: node reels.js <30s|7s> <pasta_frames>
const {chromium}=require('playwright');const fs=require('fs');
const V={'30s':[
[0,3.4,'<h1>Esse “50%&nbsp;OFF” pode sair <b>mais caro</b>.</h1>'],
[3.4,7.8,'<h1>Você vê a oferta.</h1><h2>“Faltam 3 minutos!”</h2><h2>O dedo já vai no botão.</h2>'],
[7.8,13,'<div class=k>EXEMPLO · LOJA A</div><h2>Produto: R$ 49</h2><h2>Frete: R$ 25</h2><h1><b>R$ 74</b></h1>'],
[13,18,'<div class=k>EXEMPLO · LOJA B</div><h2>Sem “50% OFF”.</h2><h2>Frete grátis.</h2><h1><b>R$ 62</b></h1>'],
[18,24,'<h1>Compare só o <b>preço final</b>.</h1><h2>Produto + frete − cupom</h2>'],
[24,30,'<h1><b>Salva</b> pra próxima compra.</h1><h2>Quer achadinhos no WhatsApp?</h2><div class=btn>Comenta CANAL</div><small class=a>Publicidade: links de afiliado</small>']],
'7s':[[0,1.8,'<h1>Antes de pagar, <b>confira</b>:</h1>'],
[1.8,5.2,'<h2><b>1</b> &nbsp;Preço com frete</h2><h2><b>2</b> &nbsp;Avaliação 3 estrelas</h2><h2><b>3</b> &nbsp;Pagar só no app</h2>'],
[5.2,7,'<h1><b>Salva</b> e usa hoje.</h1>']]};
const [,,k,dir]=process.argv,S=V[k],D=S.at(-1)[1],F=30;
(async()=>{fs.mkdirSync(dir,{recursive:true});const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
const html=`<meta charset=utf8><link rel=stylesheet href=base.css><style>body{width:1080px;height:1920px}
.logo{position:absolute;top:250px;left:84px}section{position:absolute;left:84px;right:150px;top:400px;height:1050px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;gap:38px}
h1{font-size:128px;line-height:1.03;font-weight:870;letter-spacing:-5px;text-wrap:balance}h2{font-size:66px;line-height:1.2;font-weight:700;text-wrap:balance}
.k{font-size:32px;font-weight:800;letter-spacing:4px;color:#ffb37a}.btn{background:#ff7a1a;color:#120b07;font-size:60px;font-weight:850;padding:32px 50px;border-radius:22px}.a{font-size:30px;font-weight:600;color:#ffb37a}
#bar{position:absolute;top:0;left:0;height:14px;background:#ff7a1a}</style><div id=bar></div><div class=logo>For<i>Sale</i><small>ACHADINHOS</small></div>${S.map(s=>`<section>${s[2]}</section>`).join('')}`;
fs.writeFileSync(__dirname+'/_r'+k+'.html',html);await p.goto('file://'+__dirname+'/_r'+k+'.html');await p.evaluate(()=>document.fonts.ready);
for(let f=0;f<D*F;f++){await p.evaluate(({t,S,D})=>{document.getElementById('bar').style.width=t/D*100+'%';
document.querySelectorAll('section').forEach((s,i)=>{const [a,e]=S[i];s.style.visibility=t>=a&&t<e?'visible':'hidden';
[...s.children].forEach((c,j)=>{const x=(i==0&&j==0)?1:Math.min(1,Math.max(0,(t-a-j*.55)/.3)),y=1-(1-x)**3;c.style.opacity=y;c.style.transform=`translateY(${(1-y)*60}px)`})})},{t:f/F,S:S.map(s=>[s[0],s[1]]),D});
await p.screenshot({path:`${dir}/${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:94})}
await b.close();fs.unlinkSync(__dirname+'/_r'+k+'.html')})()
