const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process');
const [PAGE,DATA,WORDSF,VO,OUT,HOOK]=process.env.V.split(',');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/'+PAGE);await p.evaluate(()=>document.fonts.load('800 50px Inter'));
await p.evaluate(([d,w,h])=>setup(d,w,h),[JSON.parse(fs.readFileSync(__dirname+'/'+DATA)),JSON.parse(fs.readFileSync(__dirname+'/'+WORDSF)),HOOK?JSON.parse(fs.readFileSync(__dirname+'/'+HOOK)):null]);
const END=+(process.env.END||54.8);
const shots=process.argv[2];
if(shots){for(const t of shots.split(',')){await p.evaluate(t=>draw(t),+t);fs.writeFileSync(`${process.argv[3]}/f${t}.jpg`,Buffer.from((await p.evaluate(()=>c.toDataURL('image/jpeg',.8))).split(',')[1],'base64'))}return b.close()}
const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-i','-','-i',__dirname+'/'+VO,'-af','apad,loudnorm=I=-14:TP=-1.5','-ar','48000','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',String(END),__dirname+'/'+OUT],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<END*30;i++){const u=await p.evaluate(t=>{draw(t);return c.toDataURL('image/jpeg',.95)},i/30);if(!ff.stdin.write(Buffer.from(u.split(',')[1],'base64')))await new Promise(r=>ff.stdin.once('drain',r))}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close()})();
