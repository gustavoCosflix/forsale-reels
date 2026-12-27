// Convite do canal para o status do WhatsApp, com QR code. Uso: node gerador/convite.js qr.svg
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const f=__dirname+'/_convite.html',qr=fs.readFileSync(process.argv[2],'utf8').replace(/^<\?xml.*?\?>/,'');
fs.writeFileSync(f,`<meta charset=utf8><link rel=stylesheet href=base.css><style>
body{width:1080px;height:1920px;position:relative}
.f{position:absolute;inset:0;background:url(fareja/r_limpo.jpg) center/cover}
.g{position:absolute;inset:0;background:linear-gradient(#120b07ee 0,#120b07cc 24%,#120b0700 36%,#120b0700 50%,#120b07f2 66%)}
h1{position:absolute;top:210px;left:70px;width:940px;font-size:88px;line-height:1.05;font-weight:880;letter-spacing:-3px;text-align:center}
.q{position:absolute;left:90px;top:1190px;width:380px;height:380px;background:#fff;border-radius:36px;padding:14px}.q svg{width:100%;height:100%;display:block}
.t{position:absolute;left:515px;top:1190px;width:490px;height:380px;display:flex;flex-direction:column;justify-content:center;gap:22px;font-size:41px;line-height:1.2;font-weight:700}
.t span{background:#1faa53;border-radius:22px;padding:16px 24px;font-weight:850;font-size:40px;align-self:flex-start}
.p{position:absolute;top:1610px;left:60px;width:960px;text-align:center;font-size:27px;font-weight:600;color:#f6e4d8}</style>
<div class=f></div><div class=g></div><h1>Achadinhos e cupons <b>direto no seu WhatsApp</b></h1>
<div class=q>${qr}</div><div class=t><span>Canal ForSale</span><div>É grátis. Os outros seguidores não veem seu número.</div><div>Aponte a câmera ou <b>toque no link</b>.</div></div>
<div class=p>Publicidade · canal com links de afiliado · personagem feito com IA</div>`);
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+f);await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:__dirname+'/../posts/convite-status.jpg',type:'jpeg',quality:94});await b.close();fs.unlinkSync(f)})()
