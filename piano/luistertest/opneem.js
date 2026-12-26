// neemt de Oefenpiano op met haar eigen klankcode. node opneem.js uit.wav lied noten.js [vanTel totTel]
const {chromium}=require('playwright'),http=require('http'),fs=require('fs');const [,,uit,lied,noten,van='0',tot='1e9']=process.argv;
const P=require('path').join(__dirname,'..')+'/';let t=fs.readFileSync(P+'index.html','utf8');
const r=(a,b)=>{if(t.split(a).length!=2)throw 'haak '+a;t=t.replace(a,()=>b)};
r("ac=new (window.AudioContext||window.webkitAudioContext)({latencyHint:'interactive'});","ac=window.__ctx;");
r("draw(now);requestAnimationFrame(frame)}","draw(now)}");
const i=t.lastIndexOf('}</script>');
t=t.slice(0,i)+`
window.__rec=async(lied,van,tot)=>{const N=(await import('./noten.js')).default;real=real||N;Object.assign(S,{src:lied,lev:N[lied].lv[3]?'3':'2',hand:'B',bpm:N[lied].bpm,loop:'all',wait:false,galm:40,ped:true,key:'4'});build();
 tot=Math.min(tot,song.len);const sec=(tot-van)*60/S.bpm+3,sr=22050;window.__ctx=new OfflineAudioContext(2,Math.ceil(sec*sr),sr);setup();
 for(let k=0;k<600&&Object.keys(BUF).length<29;k++)await new Promise(y=>setTimeout(y,50));if(Object.keys(BUF).length<29)throw 'klank '+Object.keys(BUF).length;
 seek(van);lead=0;const dt=.025;let klaar=false;
 const zet=T=>{if(T>=sec-.03)return;ac.suspend(T).then(()=>{if(!klaar){if(pos+dt*S.bpm/60>=tot-1e-3){klaar=true;hush()}else{step(dt);damp()}}zet(T+dt);ac.resume()})};zet(dt);
 const b=await ac.startRendering(),a=b.getChannelData(0),c=b.getChannelData(1),o=new Int16Array(a.length);for(let i=0;i<a.length;i++)o[i]=Math.max(-1,Math.min(1,(a[i]+c[i])/2))*32000;
 let s='';const u=new Uint8Array(o.buffer);for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(0,u.subarray(i,i+32768));return btoa(s)};
`+t.slice(i);
const srv=http.createServer((q,s)=>{const u=q.url.split('?')[0],f=u=='/noten.js'?noten:P+u.slice(1);if(u=='/'){s.writeHead(200,{'content-type':'text/html'});return s.end(t)}if(!fs.existsSync(f))return s.writeHead(404).end();s.writeHead(200,{'content-type':f.endsWith('js')?'text/javascript':'application/octet-stream'});s.end(fs.readFileSync(f))}).listen(0,async()=>{
const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.route(/^https:/,x=>x.abort());
await p.goto('http://localhost:'+srv.address().port+'/',{waitUntil:'domcontentloaded'});await p.waitForFunction('window.__rec');
const d=Buffer.from(await p.evaluate(([l,a,z])=>window.__rec(l,a,z),[lied,+van,+tot]),'base64'),h=Buffer.alloc(44);
h.write('RIFF',0);h.writeUInt32LE(36+d.length,4);h.write('WAVEfmt ',8);h.writeUInt32LE(16,16);h.writeUInt16LE(1,20);h.writeUInt16LE(1,22);h.writeUInt32LE(22050,24);h.writeUInt32LE(44100,28);h.writeUInt16LE(2,32);h.writeUInt16LE(16,34);h.write('data',36);h.writeUInt32LE(d.length,40);
fs.writeFileSync(uit,Buffer.concat([h,d]));console.log(uit,(d.length/44100).toFixed(1)+'s');await b.close();srv.close()});
