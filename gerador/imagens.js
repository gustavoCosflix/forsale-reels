const {chromium}=require('playwright');const fs=require('fs');const out=__dirname+'/../posts/';
const logo='<div class="logo">For<i>Sale</i><small>ACHADINHOS</small></div>';
const tips=[
['Compare o <b>preço final</b>','Produto + frete − cupom. O resto é enfeite.'],
['Leia as avaliações de <b>3 estrelas</b>','Costumam contar o lado bom e o ruim.'],
['Anote o preço <b>hoje</b>','Confira de novo antes da próxima promoção.'],
['Você tem <b>7&nbsp;dias</b> pra desistir','Compra online: conta do recebimento. Art. 49 do CDC.'],
['Nunca pague <b>fora do app</b>','Vendedor pediu Pix por mensagem? Não pague.']];
const slides=[['carrossel-1',`<div class=k>COMPRAS ONLINE</div><h1 style="font-size:122px">5 checagens antes de clicar em <b>comprar</b></h1><p>Leva um minuto. A 4 está na lei.</p>`,'Arrasta →'],
...tips.map((t,i)=>['carrossel-'+(i+2),`<div class=n>${i+1}</div><h1>${t[0]}</h1><p>${t[1]}</p>`,`${i+1}/5`]),
['carrossel-7',`<h1 style="font-size:112px">Salva pra <b>próxima compra</b></h1><p>Quer achadinhos já garimpados?<br>Entra no canal grátis do WhatsApp.</p><div class=btn>Comenta CANAL</div>`,'Publicidade: links de afiliado'],
['post-estatico',`<div class=k>LEMBRETE</div><h1 style="font-size:128px">Desconto bom é o que sobrevive ao <b>frete</b>.</h1><p>Olhe o preço final. Sempre.</p>`,'@forsa_le26']];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
for(const [n,h,f] of slides){fs.writeFileSync(__dirname+'/_t.html',`<meta charset=utf8><link rel=stylesheet href=base.css><style>
body{width:1080px;height:1350px;padding:84px;display:flex;flex-direction:column;border-bottom:22px solid #ff7a1a}
main{flex:1;display:flex;flex-direction:column;justify-content:center;align-items:flex-start}
h1{font-size:108px;line-height:1.04;font-weight:850;letter-spacing:-4px;text-wrap:balance}
p{font-size:46px;line-height:1.35;font-weight:550;color:#f1ddd0;margin-top:44px;text-wrap:balance}
.k{font-size:28px;font-weight:800;letter-spacing:5px;color:#ffb37a;margin-bottom:32px}
.n{font-size:230px;line-height:.9;font-weight:900;color:#ff7a1a;letter-spacing:-10px;margin-bottom:40px}
.btn{background:#ff7a1a;color:#120b07;font-size:52px;font-weight:850;padding:30px 48px;border-radius:20px;margin-top:60px}
footer{font-size:30px;font-weight:700;color:#ffb37a}</style>${logo}<main>${h}</main><footer>${f}</footer>`);
await p.goto('file://'+__dirname+'/_t.html');await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:out+n+'.jpg',type:'jpeg',quality:93})}
await b.close();fs.unlinkSync(__dirname+'/_t.html')})()
