// fast-cut pass: a new framing or cutaway at least every 3 seconds, word captions, keyword pops
const buf=document.createElement('canvas');buf.width=W;buf.height=H;const bx=buf.getContext('2d');
const POOL={cold:['door','loot'],title:['diamond'],city:['district','center'],cutaway:['center','loot'],layers:['door','camera'],leo:['center','district'],school:['district','garden'],camera:['camera','door'],crew:['flash','garden'],replica:['door','flash'],puzzle:['camera','flash'],night:['garden','center'],beat1:['door'],beat2:['flash'],beat3:['flash','camera'],boxes:['loot','flash'],morning:['loot','door'],perfect:['car','diamond'],road:['car'],forest:['forest'],evidence:['desk'],sandwich:['sandwich'],hunt:['desk','forest'],arrest:['center'],missing:['diamond','loot'],end:['diamond','door']};
// keyword pops: [phrase in narration, words on screen]
const POPS=[['finds the door','DOOR: OPEN'],['hundred million dollars','$100M+ GONE'],['ten layers of security. And','10 LAYERS'],['change hands','DIAMOND CAPITAL'],['fortune behind','FORTUNES INSIDE'],['downstairs','INTO THE VAULT'],['rents a small office','INSIDE ACCESS'],['not really','FAKE IDENTITY'],['tiny camera','HIDDEN CAMERA'],['smash and grab','THE LONG CON'],['rob','2+ YEARS'],['total darkness','NO LIGHT'],['warmth of your own','BODY HEAT'],['cut the power','NO SHORTCUTS'],['aluminum','THE TRICK'],['with tape','JUST TAPE'],['behind a shield','BLOCKED'],['one hundred and nine','109 BOXES'],['security tapes','TAPES: GONE'],['supposed to be safer','"SAFE"'],['panic','PANIC'],['Antwerp Diamond Center.','BIG MISTAKE'],['invoice','A NAME'],['disguise can hide','DNA'],['never been found','STILL MISSING'],['insurance scam','INSURANCE SCAM?'],['Experts doubt','DOUBTFUL'],['still missing','WHERE ARE THEY?']];
let CUTS=null,WORDS=false,PROBE=false;const HAS={};
const rawFill=x.fillText.bind(x);x.fillText=(s,...a)=>{if(String(s).trim()&&x.globalAlpha>.2&&parseFloat(x.font.match(/([\d.]+)px/)[1])>=30)WORDS=true;rawFill(s,...a)};
// does this shot have its own words? look at it late in the cut, once everything has appeared
function hasWords(i){if(!(i in HAS)){PROBE=true;render(CUTS[i].a+(CUTS[i].b-CUTS[i].a)*.85);PROBE=false;HAS[i]=WORDS;WORDS=false}return HAS[i]}
function cuts(){const out=[],L=TL.lines,seen={};L.forEach((l,i)=>{const a=i?l.a-.15:0,b=L[i+1]?L[i+1].a-.15:TL.dur,k=Math.max(1,Math.ceil((b-a)/3.8));for(let j=0;j<k;j++)out.push({a:a+(b-a)*j/k,b:a+(b-a)*(j+1)/k,n:i,j,k})});
 const isHero=n=>HERO.some(h=>{const s=L.findIndex(v=>v.text.startsWith(h[0]));return n>=s&&n<s+(h[3]||1)});
 out.forEach((c,i)=>{const sc=L[c.n].s;c.hero=isHero(c.n);if(!c.hero&&c.j%2==1&&POOL[sc]){seen[sc]=(seen[sc]||0)+1;c.broll=POOL[sc][(seen[sc]-1)%POOL[sc].length]}c.f=i%4});return out}
function captions(t,l){const words=(l.say||l.text).split(' '),len=words.map(w=>w.length+2),tot=len.reduce((a,b)=>a+b);if(t<l.a-.1||t>l.b+.25)return;
 let acc=0,cur=words.length-1;const p=clamp((t-l.a)/(l.b-l.a))*tot;for(let i=0;i<words.length;i++){acc+=len[i];if(p<=acc){cur=i;break}}
 // groups of up to 4 words, ending at punctuation
 const groups=[[]];words.forEach((w,i)=>{const g=groups[groups.length-1];g.push(i);if((g.length>=4||/[.,?!:]$/.test(w))&&i<words.length-1)groups.push([])});
 const g=groups.find(g=>g.includes(cur));x.font='700 62px Oswald';const ws=g.map(i=>words[i].toUpperCase()),wd=ws.map(w=>x.measureText(w).width),sp=20,total=wd.reduce((a,b)=>a+b)+sp*(ws.length-1);
 rr(960-total/2-30,958,total+60,96,14,'rgba(5,6,10,.82)');let X=960-total/2;g.forEach((i,k)=>{const on=i==cur;if(on)rr(X-9,968,wd[k]+18,76,8,'#f2b84b');text(ws[k],X,1007,62,on?'#111':'#fff','left');X+=wd[k]+sp})}
function finish(t){CUTS=CUTS||cuts();const ci=Math.max(0,CUTS.findIndex(q=>t>=q.a&&t<q.b)),c1=CUTS[ci],L=TL.lines,l=L[c1.n],u=t-c1.a,k=u/(c1.b-c1.a);
 bx.clearRect(0,0,W,H);bx.drawImage(c,0,0);x.save();x.fillStyle=C.bg;x.fillRect(0,0,W,H);
 const POW={hit:1,reveal:1.6,stamp:.8,alarm:1,thud:.45,clank:.35,door:.5,snip:.6,bag:.3,bars:.6};let sh=0;for(const[at,kind]of TL.events){const d=t-at,dur=kind=='alarm'?1.2:.35;if(d>=0&&d<dur&&POW[kind])sh=Math.max(sh,POW[kind]*(1-d/dur))}
 if(sh){x.translate(960+Math.sin(t*95)*22*sh,540+Math.cos(t*77)*16*sh);x.scale(1+.06*sh,1+.06*sh);x.translate(-960,-540)}
 if(PROBE&&c1.broll&&!(CHAPTERS[l.s]&&t-L.find(v=>v.s==l.s).a<3))WORDS=false;
 const chapter=CHAPTERS[l.s]&&t-L.find(v=>v.s==l.s).a<3;
 if(c1.broll&&!chapter){const m=[[1.05,1.22,0,0],[1.4,1.25,180,0],[1.25,1.4,-180,40],[1.3,1.12,0,-60]][c1.f];hero(c1.broll,k,t,u,m)}
 else{const zs=c1.hero?[[1,0,0],[1.3,-170,40],[1.22,170,-20],[1.4,0,60]]:[[1,0,0],[1.11,-50,20],[1.05,0,0],[1.11,50,-15]];const[z,ox,oy]=chapter?[1,0,0]:zs[c1.f];const zz=z+.035*k;
  x.translate(960,540);x.scale(zz,zz);x.translate(-960+ox*.6,-540+oy*.6);x.drawImage(buf,0,0)}
 x.restore();
 // snap on every cut: quick zoom-blur flash
 if(u<.12&&c1.a>0){x.save();x.globalAlpha=(1-u/.12)*.35;x.translate(960,540);x.scale(1.08,1.08);x.drawImage(c,-960,-540);x.restore();x.fillStyle=`rgba(255,240,215,${(1-u/.12)*.12})`;x.fillRect(0,0,W,H)}
 if(PROBE){if(c1.broll=='desk'||(c1.hero&&l.text.startsWith('In the mess')))WORDS=true;return ''}
 const own=HAS[ci];let popped=false;
 const pop=POPS.find(p=>l.text.includes(p[0]));if(pop){const at=l.a+Math.max(0,(l.text.indexOf(pop[0])/l.text.length)*(l.b-l.a)-.2),d=t-at;if(!own&&d>0&&d<2.2){popped=true;const s=d<.18?lerp(1.8,1,d/.18):1;x.save();x.translate(1460,190);x.rotate(-.05);x.scale(s,s);x.globalAlpha=clamp(Math.min(d*8,(2.2-d)*5));
    x.font='700 70px Oswald';const w=x.measureText(pop[1]).width+70;torn(0,0,w,140,c1.n,'#f2b84b');text(pop[1],0,4,70,'#15100a');x.restore()}}
 if(!own&&!popped)captions(t,l);
 return c.toDataURL('image/jpeg',.9)}
