// captions: shown only while the frame has no words of its own. No cutaways, no punch-ins: every scene holds for its whole line.
let WORDS=false;
const rawFill=x.fillText.bind(x);x.fillText=(s,...a)=>{if(String(s).trim()&&x.globalAlpha>.35&&parseFloat(x.font.match(/([\d.]+)px/)[1])>=30)WORDS=true;rawFill(s,...a)};
function captions(t,l){const words=(l.say||l.text).split(' '),len=words.map(w=>w.length+2),tot=len.reduce((a,b)=>a+b);if(t<l.a-.15||t>l.b+.4)return;
 let acc=0,cur=words.length-1;const p=clamp((t-l.a)/(l.b-l.a))*tot;for(let i=0;i<words.length;i++){acc+=len[i];if(p<=acc){cur=i;break}}
 const groups=[[]];words.forEach((w,i)=>{const g=groups[groups.length-1];g.push(i);if((g.length>=4||/[.,?!:]$/.test(w))&&i<words.length-1)groups.push([])});
 const g=groups.find(g=>g.includes(cur));x.font='700 62px Oswald';const ws=g.map(i=>words[i].toUpperCase()),wd=ws.map(w=>x.measureText(w).width),sp=20,total=wd.reduce((a,b)=>a+b)+sp*(ws.length-1);
 rr(960-total/2-30,950,total+60,96,14,'rgba(5,6,10,.82)');let X=960-total/2;g.forEach((i,k)=>{const on=i==cur;if(on)rr(X-9,960,wd[k]+18,76,8,'#f2b84b');text(ws[k],X,999,62,on?'#111':'#fff','left');X+=wd[k]+sp})}
function finish(t){const L=TL.lines;let n=0;for(let i=0;i<L.length;i++)if(t>=L[i].a-.15)n=i;
 if(!WORDS&&!L[n].text.startsWith('In the mess'))captions(t,L[n]);   // that shot is an invoice with its own writing
 return c.toDataURL('image/jpeg',.9)}
