// usage: node render.js FONTDIR [still t1,t2,...]
const {chromium}=require('playwright'),fs=require('fs'),{spawn,execFileSync}=require('child_process');
const FD=process.argv[2]+'/node_modules/@fontsource',TL=JSON.parse(fs.readFileSync(__dirname+'/timeline.json'));
const font=(n,f,w)=>`@font-face{font-family:${n};font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(`${FD}/${f}/files/${f}-latin-${w}-normal.woff2`).toString('base64')})}`;
const font2=(n,f)=>`@font-face{font-family:${n};src:url(data:font/woff2;base64,${fs.readFileSync(`${FD}/${f}/files/${f}-latin-${f=='playfair-display'?700:400}-normal.woff2`).toString('base64')})}`;
const HD=process.env.HERO_DIR,IMGS={};for(const f of HD&&fs.existsSync(HD)?fs.readdirSync(HD):[])if(f.endsWith('.png'))IMGS[f.slice(0,-4)]='data:image/jpeg;base64,'+execFileSync('ffmpeg',['-loglevel','error','-i',`${HD}/${f}`,'-q:v','2','-f','image2pipe','-c:v','mjpeg','-'],{maxBuffer:1<<26}).toString('base64');
const HTML=`<style>${font('Oswald','oswald',700)}${font('Inter','inter',600)}${font2('Playfair','playfair-display')}${font2('Elite','special-elite')}</style><canvas id=c width=1920 height=1080></canvas><script>${fs.readFileSync(__dirname+'/scene.js')}\n${fs.readFileSync(__dirname+'/collage.js')}\n${fs.readFileSync(__dirname+'/edit.js')}</script>`;
const FPS=24,N=Math.ceil(TL.dur*FPS),OUT=process.env.OUT||'/tmp/heist';
async function page(b){const p=await b.newPage();p.on('pageerror',e=>{console.error(e.message);process.exit(1)});await p.setContent(HTML);await p.evaluate(async tl=>{TL=tl;await document.fonts.load('700 40px Oswald');await document.fonts.load('600 40px Inter');await document.fonts.load('700 40px Playfair');await document.fonts.load('400 40px Elite')},TL);await p.evaluate(async m=>{for(const[k,v]of Object.entries(m)){const i=new Image();i.src=v;await i.decode();IMG[k]=i}},IMGS);return p}
const shot=async(p,t)=>Buffer.from((await p.evaluate(t=>render(t),t)).split(',')[1],'base64');
(async()=>{fs.mkdirSync(OUT,{recursive:true});const b=await chromium.launch();
 if(process.argv[3]=='still'){const p=await page(b);for(const t of process.argv[4].split(',')){fs.writeFileSync(`${OUT}/s${Math.round(t)}.jpg`,await shot(p,+t))}}
 else{const K=4;await Promise.all([...Array(K).keys()].map(async k=>{const bb=await chromium.launch(),p=await page(bb);const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',''+FPS,'-i','-','-c:v','libx264','-preset','medium','-crf','24','-pix_fmt','yuv420p',`${OUT}/part${k}.mp4`],{stdio:['pipe','inherit','inherit']});
   for(let i=Math.floor(N*k/K);i<Math.floor(N*(k+1)/K);i++){if(!ff.stdin.write(await shot(p,i/FPS)))await new Promise(r=>ff.stdin.once('drain',r))}
   ff.stdin.end();await new Promise((r,j)=>ff.on('close',c=>c?j(Error('ffmpeg '+c)):r()));await bb.close()}));}
 await b.close()})();
