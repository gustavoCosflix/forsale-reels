// uso: node quadros.js roteiro pasta [quadros de teste separados por virgula]
const {chromium}=require('playwright');const fs=require('fs');const [,,rot,dir,test]=process.argv;const W=4;
(async()=>{for(const v of ['ig','fb'])fs.mkdirSync(`${dir}/${v}`,{recursive:true});const b=await chromium.launch();
const run=async(v,fs_)=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{throw e});await p.goto(`file://${__dirname}/cena.html?r=${rot}&v=${v}`);await p.evaluate(()=>{draw(0);return document.fonts.ready});
for(const f of fs_){await p.evaluate(async t=>{draw(t);await Promise.all([...document.images].map(i=>i.decode()))},f/30);await p.screenshot({path:`${dir}/${v}/${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:94})}await p.close()};
if(test)await run('ig',test.split(',').map(Number));else{
const q0=await b.newPage();await q0.goto(`file://${__dirname}/cena.html?r=${rot}`);const [fim,ult]=await q0.evaluate(()=>[C[S.length],C[S.length-1]]);await q0.close();const N=Math.floor(fim*30),ini=Math.floor(ult*30)-6;fs.writeFileSync(`${dir}/dur`,String(N/30));const J=[];for(let i=0;i<N;i++)J.push(['ig',i]);for(let i=ini;i<N;i++)J.push(['fb',i]);
const q=Math.ceil(J.length/W);await Promise.all([...Array(W).keys()].map(async k=>{const c=J.slice(k*q,k*q+q);for(const v of ['ig','fb']){const l=c.filter(x=>x[0]==v).map(x=>x[1]);if(l.length)await run(v,l)}}));
for(let i=0;i<ini;i++){const n=String(i).padStart(4,'0')+'.jpg';fs.copyFileSync(`${dir}/ig/${n}`,`${dir}/fb/${n}`)}}
await b.close()})()
