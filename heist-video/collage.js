// paper-collage layer: ten original effects plus the 3D "hero" shots
const IMG={};
const INK='#1c1712',RED='#c0281f',HL='#d9d13a',CREAM='#efe6d2';
function torn(X,Y,w,h,seed,col=CREAM,rot=0){x.save();x.translate(X,Y);x.rotate(rot);x.shadowColor='#000a';x.shadowBlur=30;x.shadowOffsetY=14;const p=[];const n=22;
 for(let i=0;i<=n;i++)p.push([-w/2+w*i/n,-h/2+(rnd(seed+i)-.5)*14]);for(let i=1;i<=8;i++)p.push([w/2+(rnd(seed+40+i)-.5)*14,-h/2+h*i/8]);
 for(let i=n;i>=0;i--)p.push([-w/2+w*i/n,h/2+(rnd(seed+60+i)-.5)*14]);for(let i=7;i>0;i--)p.push([-w/2+(rnd(seed+90+i)-.5)*14,-h/2+h*i/8]);poly(p,col);x.shadowColor='transparent';
 for(let i=0;i<w*h/900;i++){x.fillStyle='rgba(90,70,40,.10)';x.fillRect(-w/2+rnd(seed+i*3)*w,-h/2+rnd(seed+i*7)*h,2,2)}x.restore()}
const serif=(s,X,Y,size,col=INK,al='center')=>{x.font=`700 ${size}px Playfair`;x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(s,X,Y)};
const typed=(s,X,Y,size,p,col=INK,al='left')=>{x.font=`400 ${size}px Elite`;x.fillStyle=col;x.textAlign='left';x.textBaseline='middle';const w=x.measureText(s).width;x.fillText(s.slice(0,Math.round(s.length*clamp(p))),al=='center'?X-w/2:X,Y)};
function highlight(X,Y,w,h,p){x.save();x.globalAlpha*=.75;x.fillStyle=HL;x.fillRect(X,Y,w*ease(p),h);x.restore()}
// 01 RED PEN
function redPen(X,Y,rx,ry,p){p=ease(p);if(p<=0)return;x.save();x.strokeStyle=RED;x.lineWidth=9;x.lineCap='round';x.beginPath();let a;for(let i=0;i<=90*p;i++){a=-2.6+i/90*7.1;const k=1+i/900,px=X+Math.cos(a)*rx*k,py=Y+Math.sin(a)*ry*k+Math.sin(a*3)*3;i?x.lineTo(px,py):x.moveTo(px,py)}x.stroke();circ(X+Math.cos(a)*rx*(1+p/10),Y+Math.sin(a)*ry*(1+p/10),9,'#7d1712');x.restore()}
// 04 PAGE DROP
function pageDrop(p,X,Y,w,h,rot,seed,fn){if(p<=0)return;const e=ease(p),b=Math.sin(clamp(p)*Math.PI)*.06;x.save();x.translate(X,lerp(-h,Y,e));x.rotate(rot+(1-e)*.5);x.scale(1+b,1-b);torn(0,0,w,h,seed);fn&&fn();x.restore()}
// 05 REDACTED
function redact(X,Y,w,h,p){x.fillStyle='#0b0908';x.fillRect(X,Y,w*ease(p),h)}
// 06 PAPER TITLE
function paperTitle(small,big,p,out){const e=ease(p)*(1-ease(out));if(e<=0)return;const X=lerp(-900,600,e);torn(X,870,1000,250,7,CREAM,-.025);torn(X-330,760,260,74,19,RED,-.05);
 x.save();x.translate(X,870);x.rotate(-.025);text(small,-330,-110,40,'#fff');x.font='700 92px Playfair';const w=x.measureText(big).width,k=Math.min(1,900/w);x.scale(k,k);highlight(-w/2-10,8,w+20,44,p*1.4-.4);serif(big,0,8,92);x.restore()}
// 10 ORDER STAMP
function stamp(s,X,Y,size,p,rot=-.12){if(p<=0)return;const e=ease(p*1.0),k=lerp(2.6,1,e);x.save();x.translate(X,Y);x.rotate(rot);x.scale(k,k);x.globalAlpha*=clamp(p*2);x.font=`700 ${size}px Oswald`;const w=x.measureText(s).width+60;
 rr(-w/2,-size*.72,w,size*1.44,8,null,RED,10);rr(-w/2+14,-size*.72+14,w-28,size*1.44-28,4,null,RED,3);text(s,0,4,size,RED);for(let i=0;i<260;i++){x.fillStyle='rgba(239,230,210,.55)';x.fillRect((rnd(i)-.5)*w,(rnd(i+777)-.5)*size*1.4,4,3)}x.restore()}
function desk(t){x.fillStyle='#2a221b';x.fillRect(0,0,W,H);for(let i=0;i<60;i++)line(0,i*19+rnd(i)*8,W,i*19+rnd(i+5)*8,'#33291f',3);glow(960,420,1100,'#ffdca022')}
// 02 MAP STRINGS
function stringMap(lu,t){desk(t);torn(960,540,1600,900,3,'#d9cdb0');x.save();x.globalAlpha=.9;
 poly([[250,330],[520,200],[900,240],[1180,180],[1500,250],[1690,420],[1600,640],[1300,600],[1240,760],[1370,950],[1230,940],[1080,780],[900,720],[700,760],[640,900],[360,880],[300,700],[460,560],[250,470]],'#b9ab86','#6d6047',4);x.restore();
 for(let i=1;i<9;i++)line(170,90+i*100,1750,90+i*100,'#6d604722',2);
 const A=[900,345],B=[1060,690];[[A,'ANTWERP'],[B,'TURIN']].forEach(([p,n])=>{circ(p[0],p[1],20,RED,INK,4);torn(p[0]+190,p[1],250,80,p[0],CREAM,.03);typed(n,p[0]+190,p[1],44,1,INK,'center')});
 const p=ease((lu-.6)/2.2);for(let k=0;k<3;k++){x.beginPath();x.strokeStyle=RED;x.lineWidth=5;for(let i=0;i<=60*clamp(p*1.3-k*.15);i++){const u=i/60,px=lerp(B[0],A[0],u)-Math.sin(u*Math.PI)*(120+k*70),py=lerp(B[1],A[1],u);i?x.lineTo(px,py):x.moveTo(px,py)}x.stroke()}
 typed('schematic map',1700,960,30,1,'#6d6047','center')}
// 03 CUT-OUT SPY
function cutout(X,Y,s,p,col='#23201c'){const e=ease(p);x.save();x.translate(X,lerp(H+400,Y,e));x.rotate((1-e)*.15);x.scale(s,s);x.lineJoin='round';
 const coat=[[-60,-120],[-130,-70],[-165,260],[-100,270],[-90,430],[90,430],[100,270],[165,260],[130,-70],[60,-120],[0,-60]];x.shadowColor='#000a';x.shadowBlur=30;poly(coat,col,CREAM,16);x.shadowColor='transparent';
 poly([[-60,-120],[0,40],[-45,90],[-100,-60]],'#3a352e',CREAM,3);poly([[60,-120],[0,40],[45,90],[100,-60]],'#3a352e',CREAM,3);line(0,40,0,420,CREAM,3);[110,200,290].forEach(b=>circ(30,b,9,CREAM));
 circ(0,-195,70,'#6f655a',CREAM,12);poly([[-140,-235],[140,-235],[90,-255],[75,-340],[-75,-340],[-90,-255]],col,CREAM,10);x.fillStyle=RED;x.fillRect(-76,-275,152,26);x.restore()}
// 07 SECRET INK
function secretInk(lines,lu,t){desk(t);torn(960,540,1500,860,11,'#e4d8bb',.012);typed("WHAT HIS STORY WOULD MEAN",960,220,56,1,INK,'center');
 lines.forEach(([s,at],i)=>{const p=clamp((lu-at)/1.6),Y=390+i*170;if(p>0){const fx=260+1400*p;x.save();x.beginPath();x.rect(0,Y-70,fx,140);x.clip();x.shadowColor='#7a3d10';x.shadowBlur=8*(1-p);typed(s,960,Y,50,1,'#6b3b16','center');x.restore();if(p<1)glow(fx,Y,130,'#ffb347aa')}})}
// 08 MORSE TAPE
function morse(t,p,Y=960){if(p<=0)return;const yy=lerp(H+80,Y,ease(p));torn(960,yy,2100,90,23,'#d8c9a3');let X=-(t*170)%2400;for(let i=0;i<150;i++){const dash=rnd(i%50)>.6,w=dash?54:16;for(const o of[0,2400]){x.fillStyle=INK;x.beginPath();x.roundRect(X+o,yy-8,w,16,8);x.fill()}X+=w+(rnd(i%50+9)>.8?58:24)}}
// 09 CUT STRING
function cutString(p,cut){const A=[200,250],B=[1720,420],M=[960,335],d=ease((cut-.35)/.65);[A,B].forEach(q=>{circ(q[0],q[1],26,RED,INK,5)});
 x.save();x.strokeStyle=RED;x.lineWidth=7;[[A,-1],[B,1]].forEach(([q,s])=>{x.beginPath();x.moveTo(...q);x.quadraticCurveTo(lerp(q[0],M[0],.5),lerp(q[1],M[1],.5)+d*430,lerp(M[0],q[0]+s*-60,d),M[1]+d*560);x.stroke()});x.restore();
 const k=ease(cut/.35);if(cut>0&&cut<.75){x.save();x.translate(M[0],lerp(-200,M[1]-20,k));const a=cut<.35?.5:.1;for(const s of[-1,1]){x.save();x.rotate(s*a);poly([[0,0],[s*18,-150],[0,-170]],'#cfd6e0',INK,3);circ(s*26,-215,34,null,'#cfd6e0',16);x.restore()}x.restore()}}
// ---- 3D hero shots: slow camera move, drifting motes, flicker ----
function hero(name,k,t,lu,mv){const im=IMG[name];if(!im)return;const e=ease(k),[z0,z1,dx,dy]=mv,z=lerp(z0,z1,e);x.save();x.translate(960+dx*(e-.5),540+dy*(e-.5));x.scale(z,z);x.drawImage(im,-960,-540,W,H);x.restore();
 const warm=['door','forest','sandwich','district','car','desk'].includes(name);
 for(let i=0;i<70;i++){const d=.3+rnd(i+1)*.7,X=(rnd(i)*W+t*22*d+Math.sin(t*.7+i)*30)%W,Y=((rnd(i+50)*H-t*14*d)%H+H)%H;x.fillStyle=warm?`rgba(255,222,160,${.34*d})`:`rgba(200,220,255,${.24*d})`;circ(X,Y,1+d*2.6,x.fillStyle)}
 if(name=='forest'){for(let i=0;i<14;i++){const X=((rnd(i+7)*2400+t*(60+rnd(i)*90))%2400)-240,Y=(rnd(i+70)*900+t*70*(.5+rnd(i+3)))%1150-40;x.save();x.translate(X,Y+Math.sin(t*2+i)*25);x.rotate(t*(1+rnd(i))+i);x.scale(1,Math.abs(Math.cos(t*2.3+i))+.15);poly([[-16,0],[0,-8],[18,0],[0,8]],'#c9731dcc');x.restore()}glow(1620,140,620,'#ffb75e55',.7+.3*Math.sin(t*.8))}
 if(name=='car'||name=='district')glow(960+Math.sin(t*.3)*200,300,700,'#ffb07040');
 if(name=='camera'&&Math.sin(t*6)>0)glow(1056,190,70,'#ff2a1a');
 if(name=='flash'||name=='door'||name=='loot'){x.fillStyle=`rgba(0,0,0,${.07*Math.max(0,Math.sin(t*13)*Math.sin(t*3.1))})`;x.fillRect(0,0,W,H)}}

// which narration lines show a hero shot: [line starts with, shot, [zoom from, to, pan x, pan y], number of lines]
const HERO=[['This sandwich','sandwich',[1.0,1.055,0,0]],['Someone walked','door',[1.0,1.055,0,0]],['emptied it','loot',[1.0,1.055,0,0]],['So how did lunch','sandwich',[1.055,1.0,0,0]],['Antwerp is where','district',[1.0,1.055,0,0],2],['Police watch it','center',[1.0,1.055,0,0]],
 ['According to reports','camera',[1.0,1.055,0,0],2],['From there, they slip','garden',[1.0,1.055,0,0]],['And then, there was nothing','flash',[1.0,1.055,0,0]],
 ['The plan was simple','car',[1.0,1.055,0,0]],['Those woods had','forest',[1.0,1.055,0,0],2],['In the mess, detectives','desk',[1.0,1.055,0,0]],['But the King of Keys','diamond',[1.0,1.055,0,0]]];

// ---- chapter titles and per-line collage overrides ----
const CHAPTERS={city:['PART 1','The Vault'],leo:['PART 2','The Nice Man'],crew:['PART 3','The Crew'],night:['PART 4','The Night'],road:['PART 5','The Mistake'],missing:['PART 6','The Twist']};
S.school=({t,n,lu,i0})=>{const k=n-i0;
 if(k==0){stringMap(lu,t);torn(470,860,700,130,5,CREAM,-.03);serif('The School of Turin',470,860,58)}
 else if(k==1){desk(t);[['LOCKS',1],['ALARMS',2],['DISGUISE',3],['TRANSPORT',4]].forEach(([w,i])=>pageDrop((lu-.6-i*.9)/.5,300+(i-1)*440,540,380,520,(i%2?-.05:.04),i*31,()=>{cutout(0,-40,.4,1);typed(w,0,215,42,1,INK,'center')}))}
 else{desk(t);torn(960,540,1500,800,41,'#e9dfc6');serif(k==2?'Office in the Diamond Center':'“Good morning.”',960,250,76);
  for(let i=0;i<24;i++){const a=k==2?(lu-1-i*.18)/.2:1;const X=430+(i%12)*96,Y=430+Math.floor(i/12)*130;rr(X-38,Y-50,76,100,6,'#f7f0df','#8a7a55',3);if(a>0){line(X-22,Y-30,X+22,Y+30,RED,7);line(X+22,Y-30,X-22,Y+30,RED,7)}}
  typed('each box = one month   (more than two years, as reported)',960,690,36,1,INK,'center');if(k==4)stamp('MOST BORING MAN',960,840,90,(lu-1)/.35,-.06)}};
S.puzzle=({t,n,lu,i0})=>{const k=n-i0;desk(t);const card=(i,h,p)=>pageDrop(p,380+i*580,540,500,600,[-.05,.02,.05][i],i*13+2,()=>{serif(['The Door','The Light','The Heat'][i],0,-220,64);
   if(i==0){rr(-140,-110,130,260,6,'#8a8578',INK,5);rr(10,-110,130,260,6,'#8a8578',INK,5);circ(-40,20,18,RED);circ(40,20,18,'#1f4f9a')}if(i==1){circ(0,20,90,'#ffd868',INK,6);for(let j=0;j<8;j++){const a=j*.785+t*.4;line(Math.cos(a)*115,20+Math.sin(a)*115,Math.cos(a)*160,20+Math.sin(a)*160,INK,8)}}if(i==2){cutout(0,40,.38,1);glow(0,30,190,'#ff5a2a88',.6+.4*Math.sin(t*3))}typed('sensor knows',0,235,40,1,RED,'center')});
 card(0,0,k==0?0:k==1?(lu-1.5)/.5:1);card(1,0,k<2?0:k==2?(lu-.6)/.5:1);card(2,0,k<3?0:k==3?(lu-.8)/.5:1);
 if(k==0){torn(960,540,1100,300,8);serif('Your turn.',960,540,150);redPen(960,545,420,110,(lu-1)/.9)}
 if(k==4){['NO POWER CUT','NO SMASHING','NO MISTAKES'].forEach((s,i)=>stamp(s,420+i*540,900,60,(lu-.3-i*1.8)/.3,-.08+i*.07))}
 if(k==5){x.fillStyle='#000b';x.fillRect(0,0,W,H);torn(960,520,1300,380,15);serif('How would you do it?',960,520,110);redPen(960,525,600,150,(lu-.5)/1)}};
S.morning=({t,n,lu,i0})=>{const k=n-i0;desk(t);
 if(k==0){pageDrop(lu/.6,960,540,900,760,-.03,51,()=>{serif('MONDAY',0,-220,150);typed('17 February 2003',0,-70,54,lu/1.5,INK,'center');redPen(0,-70,330,60,(lu-1.6)/.8);for(let i=0;i<5;i++)line(-330,60+i*55,330,60+i*55,'#8a7a55',4)})}
 else if(k<3){torn(960,540,760,640,57,'#b9bfca',.02);rr(660,330,600,420,14,'#6b7484',INK,6);rr(690,360,540,360,8,k==2&&lu>2.5?'#15181f':'#4a5262');circ(960,300,20,'#c9a45c',INK,4);if(k==1||lu<2.5)for(let i=0;i<9;i++)diamond(780+(i%3)*180,440+Math.floor(i/3)*100,34,t,i);torn(960,900,900,120,61);typed(k==1?'safer than anywhere else':'years of work, one drawer',960,900,48,lu/1.4,INK,'center')}
 else{pageDrop(lu/.5,700,520,700,700,-.04,71,()=>{serif('Case file',0,-270,80);['Suspects:','Witnesses:','Alarm:','Footage:'].forEach((s,i)=>{typed(s,-280,-130+i*110,46,1);redact(-20,-160+i*110,300,58,(lu-1-i*.5)/.4)})});pageDrop((lu-3)/.5,1400,560,560,300,.06,81,()=>{serif('Nothing left behind?',0,0,50);redPen(0,0,250,70,(lu-3.8)/.8)})}};
S.hunt=({t,n,lu,i0})=>{const k=n-i0;desk(t);
 if(k==0){torn(960,540,1200,320,91);serif('How strange is that?',960,540,110)}
 else if(k==1){['CAMERAS','THE DOOR','SENSORS','SCHEDULE'].forEach((s,i)=>pageDrop((lu-i*.8)/.5,300+i*440,500,380,440,[-.06,.04,-.02,.05][i],i*9+5,()=>{typed(s,0,-130,46,1,INK,'center');line(-90,40,-20,110,'#1f7a3a',26);line(-20,110,120,-30,'#1f7a3a',26)}));stamp('PLANNED FOR',960,880,90,(lu-4.5)/.3,-.05)}
 else if(k==2){cutString(1,clamp((lu-2.6)/2.4));torn(400,760,520,150,33);serif('The vault door',400,760,56);torn(1520,760,640,150,43);serif('The last evidence',1520,760,56)}
 else{[['ENVELOPE','the building',430,300],['INVOICE','a name',1490,300],['FOOD','DNA',960,830]].forEach(([a,b,X,Y],i)=>{const p=(lu-(k==3?i*1.9:0))/.5;const e=k==3?ease(p*.6-.2):1;if(e>0){line(X,Y,lerp(X,960,e),lerp(Y,520,e),RED,6)}pageDrop(p,X,Y,430,240,(i-1)*.04,i*17+1,()=>{serif(a,0,-40,58);typed(b,0,50,40,1,INK,'center')})});
   pageDrop(k==3?(lu-5)/.5:1,960,520,460,200,.02,99,()=>{serif(k==3?'?':'One man.',0,0,k==3?110:76)});if(k==4)redPen(960,520,290,140,(lu-1)/1)}};
const _miss=S.missing;S.missing=s=>{const k=s.n-s.i0,L=s.L,txt=L[s.n].text;
 if(/^(Still, look|If the boxes|No one has proven)/.test(txt)){secretInk([['Some boxes were empty before the robbery?',txt.startsWith('Still')?9:0],['Someone would know where the stones went.',txt.startsWith('If')?2.5:txt.startsWith('Still')?99:-9]],txt.startsWith('No one')?9:s.lu,s.t);if(txt.startsWith('No one'))stamp('UNPROVEN',960,840,120,(s.lu-1)/.35)}
 else if(/^(But if he is lying|Either way)/.test(txt)){desk(s.t);torn(960,450,1300,520,63);serif(txt.startsWith('But')?'A fortune, still hidden':'Someone knows more.',960,360,86);redact(520,480,880,90,txt.startsWith('But')?1:1-0*s.lu);typed(txt.startsWith('But')?'LOCATION: UNKNOWN':'',960,525,44,s.lu/1.5,CREAM,'center');morse(s.t,s.lu/.5)}
 else if(txt.startsWith('Experts doubt')){_miss({...s,n:s.i0+3})}else if(txt.startsWith('But the King')){_miss({...s,n:s.i0+4})}else _miss(s)};
function overlay(sc,txt,lu,t){ // collage accents on top of existing scenes
 if(txt.startsWith('Because Leonardo')){desk(t);glow(960,500,800,'#c0281f33');cutout(560,600,1.25,lu/.6);torn(1320,430,800,170,12);serif('Diamond merchant',1320,430,72);line(960,432,960+720*ease((lu-1.5)/.4),432,RED,14);pageDrop((lu-2.2)/.4,1320,700,760,210,.03,29,()=>{serif('Thief.',0,0,130);redPen(0,6,260,90,(lu-2.8)/.7)})}
 if(txt.startsWith('Every time a guard'))morse(t,lu/.5);
 if(txt.startsWith('And the King of Keys')){torn(1500,930,560,110,77);typed('NAME:',1260,930,44,1);redact(1420,902,320,58,(lu-1)/.6)}
 if(txt.startsWith('In the mess'))redPen(760,300,330,80,(lu-2.4)/1);
 if(txt.startsWith('The police were waiting'))stamp('ARRESTED',960,560,230,lu/.35);}
