// speelt elk nummer op elk niveau door en telt overgeslagen noten. node glitch.js [noten.js]
const {chromium}=require('playwright'),fs=require('fs'),P=require('path').join(__dirname,'..')+'/';
const N=JSON.parse(fs.readFileSync(process.argv[2]||P+'noten.js','utf8').slice(15).trim().replace(/;$/,''));
let t=fs.readFileSync(P+'index.html','utf8');t=t.replace('function hit(x,i=0){','function hit(x,i=0){if(window.__h){window.__h.push(x);return}');
const i=t.lastIndexOf('}</script>');t=t.slice(0,i)+`
window.__test=(N)=>{real=N;const uit=[];for(const lied in N)for(const lev in N[lied].lv){Object.assign(S,{src:lied,lev,hand:'B',bpm:N[lied].bpm,loop:'all',wait:false,key:'4'});pos=0;build();window.__h=[];on=true;seek(0);lead=0;
 const dt=.016;let k=0;while(pos+dt*S.bpm/60<song.len-1e-3&&k++<2e5)step(dt);const heel=[...window.__h],set=new Set(heel);const mist=song.n.filter(x=>!set.has(x)&&x.t<song.len-.05);
 let sprong=0,lus=0;const b=bars();for(let m=0;m<b.length;m++){window.__h=[];S.loop='all';seek(b[m]);lead=0;for(let q=0;q<4;q++)step(dt);const g=new Set(window.__h);if(song.n.some(x=>x.t>=b[m]-.06&&x.t<=b[m]+.03&&!g.has(x)))sprong++;
  S.loop='bar';window.__h=[];seek(b[m]);lead=0;const e=b[m+1]??song.len;const w=new Set();for(let q=0;q<4000&&pos>=b[m]-1e-6;q++){const p0=pos;step(dt);if(pos<p0)break}window.__h.forEach(x=>w.add(x));if(song.n.some(x=>x.t>=b[m]&&x.t<e-.05&&!w.has(x)))lus++}
 uit.push([lied,lev,song.n.length,'gespeeld',heel.length,'gemist',mist.length,'bij sprong mist eerste noot',sprong,'bij lus mist',lus].join(' '))}
 on=false;return uit};
`+t.slice(i);
(async()=>{const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.route('**/*',r=>r.request().url()=='http://x.test/'?r.fulfill({body:t,contentType:'text/html'}):r.abort());await p.goto('http://x.test/',{waitUntil:'domcontentloaded'});await p.waitForTimeout(300);
console.log((await p.evaluate(n=>window.__test(n),N)).join('\n'));await b.close()})();
