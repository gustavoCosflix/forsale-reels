// Arte de Stories com espaço livre para a figurinha de enquete
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const f=__dirname+'/_story.html';fs.writeFileSync(f,`<meta charset=utf8><link rel=stylesheet href=base.css><style>
body{width:1080px;height:1920px;position:relative;background:radial-gradient(circle at 50% 62%,#4a240c,#120b07 62%)}
.logo{position:absolute;top:270px;left:84px;font-size:58px}.logo small{font-size:21px;letter-spacing:8px}
.k{position:absolute;top:440px;left:84px;background:#ff7a1a;color:#120b07;font-size:42px;font-weight:850;padding:18px 32px;border-radius:24px}
h1{position:absolute;top:570px;left:84px;width:912px;font-size:122px;line-height:1.03;font-weight:870;letter-spacing:-5px}
p{position:absolute;top:1450px;left:84px;width:912px;font-size:46px;line-height:1.3;font-weight:600;color:#f6e4d8;text-align:center}</style>
<div class=logo>For<i>Sale</i><small>ACHADINHOS</small></div><div class=k>FALTAM 2 DIAS PRO NATAL</div><h1>Já comprou tudo ou tá no <b>desespero</b>?</h1><p>Vota aqui em cima 👆</p>`);
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+f);await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:__dirname+'/../posts/story-23-12.jpg',type:'jpeg',quality:94});await b.close();fs.unlinkSync(f)})()
