// uso: node telas.js pasta ig|fb quadro_inicial quadro_final [passo]
const {chromium}=require('playwright');const [,,d,v,a,b,s]=process.argv;
(async()=>{const br=await chromium.launch();const p=await br.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e);process.exit(1)});
await p.goto(`file://${__dirname}/tela.html?v=${v}`);await p.evaluate(()=>{draw(0);return document.fonts.ready});
for(let f=+a;f<+b;f+=+(s||1)){await p.evaluate(t=>draw(t),f/30);await p.screenshot({path:`${d}/${v}-${String(f).padStart(4,'0')}.png`,omitBackground:true})}
await br.close()})()
