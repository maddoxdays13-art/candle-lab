const W=1920,H=1080,c=document.getElementById('c'),x=c.getContext('2d');
let TL;
const C={bg:'#07090f',gold:'#f2b84b',red:'#ff4d4d',ice:'#8fd8ff',white:'#f4f1ea',dim:'#6b7488',steel:'#3a4356',green:'#63e6a2',paper:'#e8dcc0'};
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)), ease=v=>{v=clamp(v);return v*v*(3-2*v)}, lerp=(a,b,t)=>a+(b-a)*t;
const rnd=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
function rr(X,Y,w,h,r,f,s,lw){x.beginPath();x.roundRect(X,Y,w,h,r);if(f){x.fillStyle=f;x.fill()}if(s){x.strokeStyle=s;x.lineWidth=lw||3;x.stroke()}}
function circ(X,Y,r,f,s,lw){x.beginPath();x.arc(X,Y,Math.max(0,r),0,7);if(f){x.fillStyle=f;x.fill()}if(s){x.strokeStyle=s;x.lineWidth=lw||3;x.stroke()}}
function poly(p,f,s,lw){x.beginPath();p.forEach((q,i)=>i?x.lineTo(q[0],q[1]):x.moveTo(q[0],q[1]));x.closePath();if(f){x.fillStyle=f;x.fill()}if(s){x.strokeStyle=s;x.lineWidth=lw||3;x.stroke()}}
function line(a,b,d,e,col,lw,dash){x.save();x.strokeStyle=col;x.lineWidth=lw||3;if(dash)x.setLineDash(dash);x.beginPath();x.moveTo(a,b);x.lineTo(d,e);x.stroke();x.restore()}
function text(s,X,Y,size,col=C.white,al='center',font='Oswald'){x.font=`${font=='Oswald'?700:600} ${size}px ${font}`;x.fillStyle=col;x.textAlign=al;x.textBaseline='middle';x.fillText(s,X,Y)}
function fade(a,fn){if(a<=0)return;x.save();x.globalAlpha*=clamp(a);fn();x.restore()}
function glow(X,Y,r,col,a=1){const g=x.createRadialGradient(X,Y,0,X,Y,r);g.addColorStop(0,col);g.addColorStop(1,'transparent');fade(a,()=>{x.fillStyle=g;x.fillRect(X-r,Y-r,2*r,2*r)})}
function diamond(X,Y,s,t=0,i=0){const p=[[X-s,Y-s*.3],[X-s*.55,Y-s*.75],[X+s*.55,Y-s*.75],[X+s,Y-s*.3],[X,Y+s]];poly(p,'#bfeaff','#fff',1.5);poly([[X-s*.4,Y-s*.3],[X+s*.4,Y-s*.3],[X,Y+s]],'#7cc6ee');const k=Math.max(0,Math.sin(t*3+i*2.1));if(k>.8){const l=s*2*(k-.8)*5;line(X-l,Y-s*.5,X+l,Y-s*.5,'#fff',2);line(X,Y-s*.5-l,X,Y-s*.5+l,'#fff',2)}}
function person(X,Y,s,col='#11151f',rim=C.gold){x.save();x.translate(X,Y);x.scale(s,s);x.beginPath();x.moveTo(-90,200);x.bezierCurveTo(-90,60,-50,40,0,40);x.bezierCurveTo(50,40,90,60,90,200);x.closePath();x.fillStyle=col;x.fill();x.strokeStyle=rim;x.lineWidth=3;x.stroke();circ(0,-18,48,col,rim,3);x.restore()}
function label(s,X,Y,col=C.gold,size=34){x.font=`700 ${size}px Oswald`;const w=x.measureText(s).width+40;rr(X-w/2,Y-size*.75,w,size*1.5,6,'#0b0f18ee',col,2);text(s,X,Y,size,col)}
function grid(t,col='#101624'){for(let i=0;i<W+80;i+=80)line((i-(t*6)%80),0,(i-(t*6)%80),H,col,1);for(let j=0;j<H;j+=80)line(0,j,W,j,col,1)}

// ---------- vault door & room ----------
function wheel(X,Y,r,a){circ(X,Y,r,null,'#aeb8cc',r*.09);for(let i=0;i<6;i++){const q=a+i*Math.PI/3;line(X,Y,X+Math.cos(q)*r*1.25,Y+Math.sin(q)*r*1.25,'#aeb8cc',r*.08);circ(X+Math.cos(q)*r*1.25,Y+Math.sin(q)*r*1.25,r*.1,'#d7deec')}circ(X,Y,r*.22,'#d7deec')}
function boxWall(X,Y,cols,rows,bw,bh,open){for(let r=0;r<rows;r++)for(let k=0;k<cols;k++){const i=r*cols+k,px=X+k*bw,py=Y+r*bh,o=open(i);rr(px+3,py+3,bw-6,bh-6,3,o?'#05070b':'#343e54',o?'#1b2232':'#55627f',2);if(!o){circ(px+bw*.75,py+bh*.5,4,'#c9a45c')}else{poly([[px+3,py+3],[px-bw*.18,py-6],[px-bw*.18,py+bh-12],[px+3,py+bh-3]],'#283044','#55627f',1.5)}}}
function vaultRoom(t,openAmt,looted){
 x.fillStyle='#0b0e16';x.fillRect(0,0,W,H);
 poly([[0,H],[420,720],[1500,720],[W,H]],'#141a27');
 for(let i=0;i<9;i++)line(960+(i-4)*135,720,960+(i-4)*330,H,'#222b3d',2);
 boxWall(430,160,11,7,96,80,i=>looted&&rnd(i)<.62);
 rr(410,140,1096,580,8,null,'#6d7890',14);
 if(looted){for(let i=0;i<34;i++){const px=350+rnd(i+5)*1200,py=770+rnd(i+50)*230;x.save();x.translate(px,py);x.rotate(rnd(i+9)*2-1);rr(-50,-18,100,36,3,'#2c3448','#65728f',2);x.restore()}
  for(let i=0;i<40;i++)diamond(380+rnd(i+70)*1150,760+rnd(i+90)*260,6+rnd(i)*9,t,i);
  for(let i=0;i<9;i++){const px=450+rnd(i+200)*1000,py=790+rnd(i+300)*200;poly([[px,py],[px+80,py],[px+68,py-26],[px+12,py-26]],C.gold,'#8a6420',2)}}
 // door swinging on right hinge
 const s=1-openAmt*.86;x.save();x.translate(1506,430);x.scale(s,1);rr(-1096,-290,1096,580,14,'#2b3346','#8995ad',8);for(let i=0;i<14;i++){circ(-1060+i*79,-258,9,'#8995ad');circ(-1060+i*79,258,9,'#8995ad')}wheel(-548,0,105,t*.2);x.restore();
}
function flashlight(t){const fx=960+Math.sin(t*.55)*520,fy=560+Math.cos(t*.8)*220;const g=x.createRadialGradient(fx,fy,90,fx,fy,760);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.93)');x.fillStyle=g;x.fillRect(0,0,W,H)}

// ---------- scenes: (u = seconds in scene, t = global, L = lines, n = current line idx, lu = seconds in line) ----------
const S={};
S.cold=(s)=>{const{t,lu,u}=s,n=s.n-4;   // lines 0-3 are the hook, shown as 3D shots
 if(n==0){grid(t);text('MONDAY MORNING',960,390,130);fade((lu-1)/.5,()=>text('FEBRUARY 2003',960,540,80,C.gold));fade((lu-2.4)/.5,()=>{text('ANTWERP, BELGIUM',960,660,60,C.ice)})}
 else if(n<4){const open=n==1?ease((lu-2.2)/2):1;vaultRoom(t,open,true);if(n<3)flashlight(t);
  if(n==2){[['CASH',520],['GOLD',900],['LOOSE DIAMONDS',1360]].forEach(([w,px],i)=>fade((lu-1-i*.9)/.3,()=>label(w,px,90)))}
  if(n==3){fade(lu/.4,()=>{x.fillStyle='#000a';x.fillRect(0,0,W,H)});text('$'+Math.round(100*ease(lu/2))+',000,000+',960,440,190,C.gold);fade((lu-2.2)/.3,()=>text('NO ALARM RANG',960,660,70,C.red));fade((lu-3.2)/.3,()=>text('NOBODY SAW A THING',960,760,70))}}
 else{grid(t);for(let i=0;i<10;i++){const a=ease((lu-i*.18)/.4);fade(a,()=>rr(300+i*8,880-i*74,560-i*16,62,6,'#1a2133',C.ice,2));if(lu>2.6+i*.06)text('✓',900,912-i*74,44,C.green)}text('10 LAYERS OF SECURITY',580,1010,40,C.dim);
  const a=ease((lu-4.2)/.5);fade(a,()=>{glow(1390,480,420,'#f2b84b55');text('?',1390,480+Math.sin(t*2)*10,460,C.gold);text('UNDONE BY SOMETHING ORDINARY',1390,830,52)})}};
S.title=({u,t})=>{vaultRoom(t,0,false);x.fillStyle='rgba(3,4,8,.78)';x.fillRect(0,0,W,H);const k=1+u*.015;x.save();x.translate(960,540);x.scale(k,k);text('THE VAULT THAT',0,-110,140);fade((u-.8)/.5,()=>text("COULDN'T BE ROBBED",0,80,170,C.gold));x.restore()};
S.city=({u,t,n})=>{x.fillStyle=C.bg;x.fillRect(0,0,W,H);const z=1+ease(u/14)*.45;x.save();x.translate(960,540);x.scale(z,z);x.translate(-960,-540);
 for(let i=0;i<14;i++)for(let j=0;j<9;j++){const X=i*150-60+rnd(i*9+j)*14,Y=j*130-40;const hot=i>=5&&i<=8&&j>=3&&j<=5;rr(X,Y,118,98,6,hot?'#2a2416':'#121826',hot?'#7a6230':'#1f283a',2);for(let k=0;k<6;k++)if(rnd(i*31+j*7+k)>.5){x.fillStyle=hot?C.gold:'#33415e';x.fillRect(X+14+(k%3)*34,Y+22+(k>2?34:0),16,12)}if(hot&&n>=1&&rnd(i+j*3)>.4)diamond(X+60,Y+55,15,t,i+j)}
 rr(40,905,330,90,8,'#222b40',C.ice,3);text('CENTRAL STATION',205,950,36,C.ice);
 if(n>=2){for(let k=0;k<5;k++){const cx=[730,1180,900,1330,760][k],cy=[370,400,800,650,690][k],a=t*.7+k*2;x.beginPath();x.moveTo(cx,cy);x.arc(cx,cy,130,a,a+.7);x.fillStyle='rgba(255,77,77,.2)';x.fill();circ(cx,cy,9,C.red)}
  glow(975,525,180,'#f2b84b99');rr(915,480,120,98,6,C.gold,'#fff',4);diamond(975,525,24,t)}
 x.restore();label(n>=2?'ANTWERP DIAMOND CENTER':'THE DIAMOND DISTRICT',960,90,C.gold,44);text('stylized map',1830,1050,22,C.dim)};
function building(t,showVault){x.fillStyle=C.bg;x.fillRect(0,0,W,H);x.fillStyle='#17130f';x.fillRect(0,640,W,440);line(0,640,W,640,'#7d8aa5',5);
 rr(660,130,600,510,4,'#151c2c','#7d8aa5',4);for(let r=0;r<6;r++)for(let k=0;k<6;k++){x.fillStyle=rnd(r*6+k)>.6?'#f2b84b':'#263350';x.fillRect(695+k*92,165+r*75,62,45)}rr(915,560,90,80,3,'#090c13','#7d8aa5',3);
 rr(610,700,700,300,6,'#0d111c','#f2b84b',5);fade(showVault,()=>{glow(960,850,360,'#f2b84b44');boxWall(640,730,21,9,30,27,()=>false)})}
S.cutaway=({u,t,n,lu})=>{building(t,n>=1?ease(lu/1):.25);
 const p=ease((u-.8)/3);person(lerp(830,960,p),lerp(560,880,p),.42);
 label('DIAMOND CENTER',960,80,C.ice,44);fade(n>=1?lu/.5:0,()=>{label('THE VAULT',400,850,C.gold,48);line(490,850,610,850,C.gold,3);text(Math.round(189*ease((lu-1)/2))+'',1580,820,190,C.gold);text('SAFE DEPOSIT BOXES',1580,950,44)});text('illustration',1830,1050,22,C.dim)};
const LAYERS=['SECURITY CAMERAS','STEEL VAULT DOOR','COMBINATION: 100,000,000','KEY LOCK','MAGNETIC FIELD SENSOR','INFRARED DETECTOR','LIGHT SENSOR','SEISMIC SENSOR','DOPPLER RADAR'];
S.layers=({t,n,lu,i0,L})=>{grid(t);const k=n-i0;const cnt=k==0?ease(lu)*1:k==1?1+ease(lu/3)*2:k==2?3+ease(lu/5)*4:k==3?7+ease(lu/3)*2:9;
 LAYERS.forEach((s,i)=>{const a=ease(cnt-i);fade(a,()=>{const Y=90+i*100;rr(110-(1-a)*200,Y,760,82,8,'#131a2a',i==Math.ceil(cnt)-1?C.gold:'#33415e',3);text((i+1)+'',165-(1-a)*200,Y+42,46,C.gold);text(s,230-(1-a)*200,Y+42,44,C.white,'left')})});
 const cx=1400,cy=500;
 if(k<=1||k==2&&lu<1.5){circ(cx,cy,300,'#1c2334','#8995ad',10);for(let i=0;i<60;i++){const q=i/60*6.283+t*.5;line(cx+Math.cos(q)*260,cy+Math.sin(q)*260,cx+Math.cos(q)*(i%5?280:240),cy+Math.sin(q)*(i%5?280:240),'#aeb8cc',3)}wheel(cx,cy,110,t*1.4);text(String(Math.floor(rnd(Math.floor(t*12))*1e8)).padStart(8,'0'),cx,880,90,C.gold)}
 else if(k<4){for(let i=1;i<=4;i++){const r=((t*.6+i/4)%1)*420;circ(cx,cy,r,null,`rgba(143,216,255,${1-r/420})`,5)}x.save();x.translate(cx,cy);rr(-120,-150,240,300,16,'#1c2334',C.ice,5);circ(0,-40,50,'#0a0d14',C.red,6);circ(0,-40,16+Math.sin(t*6)*5,C.red);for(let i=0;i<4;i++)line(-80,50+i*22,80,50+i*22,'#55627f',6);x.restore()}
 else{text('10',cx,440,420,C.gold);text('LAYERS OF SECURITY',cx,720,70);fade((lu-3)/.5,()=>text('On paper: impossible.',cx,830,44,C.dim))}};
function dossier(X,Y,w,h){rr(X,Y,w,h,10,C.paper);for(let i=0;i<h;i+=34)line(X+20,Y+i+30,X+w-20,Y+i+30,'#cbbd9c',1)}
S.leo=({t,n,lu,i0})=>{const k=n-i0;
 if(k==0){grid(t);x.save();x.translate(960,540);x.rotate(-.02);dossier(-620,-340,1240,680);rr(-560,-270,380,480,4,'#3a3428');person(-370,-40,1.35,'#15120d','#8a7a55');text('LEONARDO',40,-200,86,'#1c1812','left');text('NOTARBARTOLO',40,-95,86,'#1c1812','left');fade((lu-1.6)/.4,()=>text('ITALIAN DIAMOND MERCHANT',44,40,46,'#5a4e38','left'));fade((lu-3.2)/.3,()=>text('FRIENDLY.',44,130,52,'#5a4e38','left'));fade((lu-4.1)/.3,()=>text('FORGETTABLE.',290,130,52,'#5a4e38','left'));x.restore()}
 else if(k<3){building(t,1);rr(700,390,140,75,4,null,C.gold,6);fade(k==1?(lu-.5)/.3:1,()=>{label('HIS OFFICE',480,425);line(580,425,695,425,C.gold,3)});fade(k==1?(lu-2.5)/.3:1,()=>{label('HIS DEPOSIT BOX',370,850);line(520,850,640,850,C.gold,3)});const p=k==2?(Math.sin(lu*.9-1.5)+1)/2:0;person(lerp(770,1150,p),lerp(430,890,k==2?1:0),.4);if(k==2)label('HE CAN VISIT ANY TIME',960,80,C.gold,48)}
 else{x.fillStyle=C.bg;x.fillRect(0,0,W,H);glow(960,500,700,'#ff4d4d44',ease((lu-2)/.5));person(960,420,2.0,'#05070b',C.red);fade((lu-.3)/.3,()=>text('DIAMOND MERCHANT',960,140,90,C.dim));fade((lu-1.8)/.2,()=>line(590,140,1330,140,C.red,12));fade((lu-2.4)/.2,()=>text('THIEF. FROM TURIN.',960,975,120,C.red))}};
S.camera=({t,n,lu,i0})=>{x.fillStyle='#090c13';x.fillRect(0,0,W,H);
 rr(360,260,760,700,14,'#2b3346','#8995ad',8);wheel(740,640,130,n>i0?Math.sin(t*2.2)*2:0);rr(590,120,300,90,6,'#1c2334','#55627f',3);circ(740,165,13,'#000',C.red,4);if(Math.sin(t*6)>0)circ(775,145,6,C.red);
 label('HIDDEN CAMERA (AS REPORTED)',740,60,C.red,36);person(220,700,1.2,'#1a2133',C.ice);
 fade(n>i0?lu/.5:0,()=>{poly([[752,170],[1220,300],[1220,760]],'rgba(255,77,77,.08)');rr(1220,300,600,460,18,'#111','#8995ad',6);x.fillStyle='#0f2418';x.fillRect(1245,325,550,410);circ(1520,530,150,null,C.green,6);for(let i=0;i<40;i++){const q=i/40*6.283;line(1520+Math.cos(q)*130,530+Math.sin(q)*130,1520+Math.cos(q)*148,530+Math.sin(q)*148,C.green,2)}const d=Math.floor(clamp(lu/1,0,4));text(['••','••','••','••'].map((v,i)=>i<d?'✱✱':v).join('  '),1520,700,40,C.green);line(1520,530,1520+Math.cos(t*2.2)*120,530+Math.sin(t*2.2)*120,C.green,8);text('● REC',1300,360,34,C.red);for(let j=0;j<14;j++)line(1245,330+j*30+(t*40)%30,1795,330+j*30+(t*40)%30,'#ffffff10',3)})};
const CREW=[['THE GENIUS','alarm expert',C.ice],['THE MONSTER','locks & electrics',C.red],['SPEEDY','nervous old friend',C.green],['KING OF KEYS','never identified',C.gold]];
S.crew=({t,n,lu,i0})=>{const k=n-i0;grid(t);label('CREW NICKNAMES, AS LEONARDO LATER TOLD IT',960,80,C.gold,40);
 const shown=k==0?0:k==1?(lu>3?2:1):k==2?3:4;
 CREW.forEach(([nm,d,col],i)=>{const X=150+i*420,on=i<shown,hl=(k==1&&i==shown-1)||(k==2&&i==2)||(k==3&&i==3);const Y=hl?210:250;rr(X,Y,360,640,14,'#121826',on?col:'#263350',hl?7:3);if(on){person(X+180,Y+240,1.15,'#05070b',col);text(nm,X+180,Y+510,54,col);text(d,X+180,Y+580,34,C.white,'center','Inter')}else text('?',X+180,Y+300,200,'#263350')});
 if(k==2)fade((lu-1.6)/.3,()=>label('REMEMBER HIM',1170,940,C.red,60));if(k==3)fade((lu-2)/.3,()=>label('IDENTITY: UNKNOWN',1590,940,C.gold,52))};
S.replica=({t,n,lu,i0})=>{const k=n-i0,dark=k==0?ease((lu-4)/1.5):0;x.fillStyle='#0a2346';x.fillRect(0,0,W,H);grid(t,'#17386a');
 const p=ease(lu/3.5);x.save();if(k==0){x.setLineDash([2400*p,3000])}rr(520,200,880,640,4,null,'#cfe6ff',6);x.restore();
 fade(k?1:ease((lu-1.5)/1),()=>{for(let i=0;i<12;i++){rr(545+i*70,222,60,50,2,null,'#8fb8e8',2);rr(545+i*70,768,60,50,2,null,'#8fb8e8',2)}for(let i=0;i<8;i++){rr(542,300+i*56,50,46,2,null,'#8fb8e8',2);rr(1328,300+i*56,50,46,2,null,'#8fb8e8',2)}rr(860,832,200,18,2,'#cfe6ff');text('VAULT DOOR',960,890,36,'#cfe6ff')});
 person(760+Math.sin(t*.9)*150,480,.7,'#0a2346','#cfe6ff');person(1130+Math.cos(t*.7)*130,560,.7,'#0a2346','#cfe6ff');
 fade(dark,()=>{x.fillStyle='#000c';x.fillRect(0,0,W,H);text('PRACTICE UNTIL IT WORKS IN THE DARK',960,540,90,C.gold)});label('PRACTICE REPLICA (REPORTED)',960,100,C.ice,44);
 if(k==1){fade(lu/.4,()=>{x.fillStyle='#000d';x.fillRect(0,0,W,H);text('THEN THEY WAITED',960,380,130);for(let i=0;i<7;i++){const a=i==6,X=390+i*170;rr(X,560,140,140,10,lu>2&&i>=5?'#f2b84b':'#1a2133','#55627f',3);text('MTWTFSS'[i],X+70,630,70,lu>2&&i>=5?'#111':C.white)}})}};
S.night=({t,n,lu,i0})=>{const k=n-i0;x.fillStyle='#060912';x.fillRect(0,0,W,H);for(let i=0;i<90;i++){x.fillStyle='#ffffff55';x.fillRect(rnd(i)*W,rnd(i+99)*H,2,2)}
 if(k==0){circ(1500,240,110,'#e9e4d0');circ(1545,215,100,'#060912');text('SATURDAY',960,450,170);text('FEBRUARY 15',960,640,130,C.gold);return}
 rr(220,250,460,520,6,'#1a1f2c','#55627f',4);text('EMPTY OFFICE',450,320,46,C.dim);text('BUILDING',450,385,46,C.dim);
 rr(730,250,360,520,6,'#102418','#2f6b45',4);for(let i=0;i<14;i++)circ(760+rnd(i+3)*300,300+rnd(i+33)*420,18+rnd(i)*18,'#1d4a2e');text('SHARED GARDEN',910,810,40,C.green);
 rr(1140,250,560,520,6,'#2a2416',C.gold,5);text('DIAMOND CENTER',1420,320,52,C.gold);
 rr(220,880,1480,100,0,'#161b27');text('STREET',960,930,40,C.dim);[1250,1600].forEach((cx,j)=>{x.beginPath();x.moveTo(cx,790);x.arc(cx,790,200,.9+Math.sin(t+j)*.3,2.1+Math.sin(t+j)*.3);x.fillStyle='rgba(255,77,77,.2)';x.fill();circ(cx,790,12,C.red)});
 const pts=[[330,600],[640,560],[910,520],[1200,520],[1420,560]],p=k==1?ease((lu-1)/8)*2.6:2.6+ease(lu/3)*1.4;
 for(let i=0;i<4;i++){const f=clamp(p-i);if(f>0)line(pts[i][0],pts[i][1],lerp(pts[i][0],pts[i+1][0],f),lerp(pts[i][1],pts[i+1][1],f),C.gold,8,[22,14])}
 const i=Math.min(3,Math.floor(p)),f=clamp(p-i);circ(lerp(pts[i][0],pts[i+1][0],f),lerp(pts[i][1],pts[i+1][1],f),18,C.gold,'#fff',4);
 if(k==2)fade(lu/.5,()=>{label('...AND DOWN',1420,680,C.gold,46)});text('stylized plan',1830,1050,22,C.dim)};
function hud(n,name){for(let i=0;i<3;i++){rr(660+i*210,40,190,18,9,i<n?C.green:'#263350')}text(name,960,110,56,C.gold)}
S.beat1=({t,n,lu,i0})=>{const k=n-i0;grid(t);hud(k==2?1:0,'OBSTACLE 1: THE MAGNETIC SENSOR');
 const slide=k==2?ease(lu/2.5):0,sep=k==0?ease((lu-2.5)/1)*(1-ease((lu-5.5)/.5)):0;
 rr(330,200,560,760,10,'#222a3c','#55627f',6);text('DOOR FRAME',610,900,40,C.dim);const dx=slide*440+sep*220;rr(900+dx,200,560,760,10,'#2b3346','#8995ad',6);text('DOOR',1180+dx,900,40,C.dim);
 const plate=k>=1?(k==1?ease((lu-.5)/2):1):0,ox=k==2?-slide*120:0,oy=k==2?slide*180:0;
 rr(760+ox,480+oy,120,140,8,'#c94b4b','#fff',3);rr(910+(k==2?ox:dx),480+oy,120,140,8,'#4b7bc9','#fff',3);
 if(sep<.1)for(let i=0;i<3;i++)circ(895+ox,550+oy,(t*40+i*20)%60,null,'rgba(143,216,255,.7)',3);
 if(sep>.2){text('ALARM!',960,350,170,Math.sin(t*16)>0?C.red:C.white);x.fillStyle=`rgba(255,0,0,${.12*(Math.sin(t*16)>0)})`;x.fillRect(0,0,W,H)}
 if(plate>0){rr(745+ox,lerp(1150,455,plate)+oy,300,26,4,'#dfe5ee','#fff',2);rr(745+ox,lerp(1330,620,plate)+oy,300,26,4,'#dfe5ee','#fff',2);fade((lu-1)/.3+(k==2?1:0),()=>label('ALUMINUM SLAB',960+ox,420+oy,C.white,36))}
 if(k==2)fade((lu-2)/.4,()=>text('SENSOR: "ALL CLOSED."',1180,330,60,C.green))};
S.beat2=({t,n,lu,i0})=>{const k=n-i0;hudBg();const tape=k==1?ease(lu/1):0;
 circ(960,560,250,'#1c2334','#8995ad',10);circ(960,560,150,'#0a0d14','#55627f',6);circ(960,560,70,tape>0.9?'#222':'#ffe9a8');if(!tape){glow(960,560,260,'#ffe9a855',.6+Math.sin(t*3)*.4);text('z z z',1290,360+Math.sin(t*2)*15,80,C.dim)}
 fade(k==0?(lu-3)/.5:1-tape,()=>{poly([[0,760],[900,520],[900,600],[0,1080]],'rgba(255,233,168,.3)')});
 if(tape){x.save();x.translate(lerp(1900,960,tape),560);x.rotate(-.35);rr(-230,-75,460,150,4,'#9aa0a6ee');for(let i=0;i<12;i++)line(-220+i*40,-70,-200+i*40,70,'#ffffff30',2);x.restore()}
 hud(1,'OBSTACLE 2: THE LIGHT SENSOR');if(k==1)fade((lu-1)/.3,()=>label('TAPE.',960,940,C.green,90))};
function hudBg(){x.fillStyle=C.bg;x.fillRect(0,0,W,H);grid(0)}
S.beat3=({u,t,lu})=>{hudBg();const p=ease((lu-1.5)/4.5),sx=lerp(420,1420,p);
 rr(1600,420,90,220,20,'#1c2334',C.red,5);circ(1620,530,28,C.red);
 const blocked=ease((p-.85)/.15);fade(1-blocked,()=>poly([[1600,530],[200,170],[200,900]],'rgba(255,77,77,.16)'));fade(1-blocked,()=>{for(let i=1;i<5;i++)circ(1600,530,((t*.4+i/5)%1)*900,null,'rgba(255,77,77,.12)',3)});
 person(sx-130,560,1.2,'#05070b',C.ice);rr(sx,330,50,420,12,'#dfe5ee',C.ice,4);label('SHIELD',sx+20,800,C.ice,36);label('INFRARED DETECTOR',1620,340,C.red,34);
 hud(blocked>.9?3:2,'OBSTACLE 3: THE INFRARED DETECTOR');fade(blocked,()=>text('BLIND.',960,950,110,C.green))};
S.boxes=({u,t,n,lu,i0,L})=>{const k=n-i0;x.fillStyle=C.bg;x.fillRect(0,0,W,H);
 const prog=ease((u-(L[i0+1].a-L[i0].a))/(L[i0+2].b-L[i0+1].a));const N=Math.floor(109*prog);
 const order=[...Array(189).keys()].sort((a,b)=>rnd(a+1)-rnd(b+1)),op=new Set(order.slice(0,N));
 boxWall(120,130,21,9,80,88,i=>op.has(i));
 for(let i=0;i<Math.floor(N/2);i++)diamond(140+rnd(i+11)*1650,980+rnd(i+500)*60,8+rnd(i)*8,t,i);
 text(N+' / 189 BOXES OPENED',960,65,64,C.gold);
 if(k==1){['DIAMONDS','GOLD BARS','JEWELRY','BANKNOTES'].forEach((w,i)=>fade((lu-3-i*.65)/.25,()=>label(w,360+i*400,540,C.white,56)))}
 if(k==3)fade(lu/.4,()=>{x.fillStyle='#000c';x.fillRect(0,0,W,H);text('5:30 AM',960,450,260);fade((lu-1.8)/.4,()=>text('GONE. WITH THE SECURITY TAPES.',960,700,70,C.gold))})};
function car(X,Y,s,t){x.save();x.translate(X,Y);x.scale(s,s);poly([[-200,0],[-190,-60],[-100,-75],[-55,-135],[90,-135],[150,-75],[210,-60],[215,0]],'#1c2334',C.gold,3);poly([[-85,-78],[-48,-122],[10,-122],[10,-78]],'#8fd8ff55');poly([[28,-78],[28,-122],[80,-122],[125,-78]],'#8fd8ff55');[-120,130].forEach(w=>{circ(w,0,45,'#05070b','#aeb8cc',6);line(w,0,w+Math.cos(t*12)*30,Math.sin(t*12)*30,'#aeb8cc',5)});x.restore()}
function highway(t,speed){const g=x.createLinearGradient(0,0,0,700);g.addColorStop(0,'#0b1230');g.addColorStop(1,'#b86a4a');x.fillStyle=g;x.fillRect(0,0,W,700);for(let i=0;i<30;i++){const X=((i*140-t*speed*.25)%2200+2200)%2200-140;poly([[X,700],[X+60,520-rnd(i)*90],[X+120,700]],'#101a1c')}x.fillStyle='#14171f';x.fillRect(0,700,W,380);for(let i=0;i<14;i++){const X=((i*180-t*speed)%2520+2520)%2520-180;x.fillStyle='#e8dcc0';x.fillRect(X,880,90,12)}}
S.perfect=({t,n,lu,i0})=>{const k=n-i0;if(k==0){x.fillStyle=C.bg;x.fillRect(0,0,W,H);['NO FACES','NO ALARM','NO WITNESSES'].forEach((w,i)=>fade((lu-i*.8)/.2,()=>text(w,960,300+i*240,160,i==2?C.gold:C.white)))}
 else{highway(t,500);car(960,840,1.5,t);if(k==1)label('NEXT STOP: ITALY',960,120,C.gold,60);else fade((lu-1)/.4,()=>{text('...THE GARBAGE.',960,260,140,C.white)})}};
function bag(X,Y,s){x.save();x.translate(X,Y);x.scale(s,s);x.beginPath();x.moveTo(-15,-60);x.bezierCurveTo(-90,-20,-90,60,0,62);x.bezierCurveTo(90,60,90,-20,15,-60);x.closePath();x.fillStyle='#2a2f3a';x.fill();x.strokeStyle='#8995ad';x.lineWidth=3;x.stroke();line(-18,-75,0,-55,'#8995ad',5);line(18,-75,0,-55,'#8995ad',5);x.restore()}
S.road=({t,n,lu,i0,u})=>{const k=n-i0;const stop=k==2;highway(stop?0:t,k==1?900:450);
 if(k==0){car(960,840,1.5,t);label('THE PLAN: BURN EVERYTHING, FAR AWAY',960,120,C.gold,52);bag(900,620,.9);bag(1010,630,.8)}
 if(k==1){car(960+Math.sin(t*25)*6,840,1.5,t);label('SPEEDY PANICS',960,140,C.red,90);x.fillStyle=`rgba(255,0,0,${.08+.06*Math.sin(t*10)})`;x.fillRect(0,0,W,H)}
 if(k==2){car(500,840,1.5,0);for(let i=0;i<4;i++){const p=ease((lu-.5-i*.5)/1.2);if(p>0)bag(lerp(650,1150+i*170,p),lerp(760,760,p)-Math.sin(p*3.14)*320,1)}}};
function trees(t){const g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,'#24413f');g.addColorStop(1,'#0a1210');x.fillStyle=g;x.fillRect(0,0,W,H);for(let i=0;i<26;i++){const X=rnd(i)*W,s=.6+rnd(i+40)*1.2;x.fillStyle=s>1.2?'#0a1714':'#142a25';x.fillRect(X-9*s,500,18*s,340);for(let j=0;j<3;j++)poly([[X-110*s+j*18,600-j*120*s],[X,380-j*120*s],[X+110*s-j*18,600-j*120*s]],s>1.2?'#0c1f1a':'#17332c')}x.fillStyle='#121a14';x.fillRect(0,800,W,280)}
S.forest=({t,n,lu,i0})=>{const k=n-i0;trees(t);[[1050,870],[1180,900],[1310,860],[1430,910]].forEach(([a,b])=>bag(a,b,1.2));
 const p=k==0?ease(lu/6):1;person(lerp(-100,760,p),690,1.1,'#1b1710',C.paper);
 if(k<2)label('AUGUST VAN CAMP, RETIRED GROCER',620,130,C.paper,48);
 if(k==2){[['VIDEO TAPE',0],['TORN PAPERS',1],['ENVELOPE',2]].forEach(([nm,i])=>fade((lu-i*1)/.3,()=>{const X=330+i*420,Y=420;x.save();x.translate(X,Y);x.rotate((i-1)*.08);if(i==0){rr(-150,-90,300,180,10,'#111','#777',4);circ(-60,0,35,'#333','#ddd',4);circ(60,0,35,'#333','#ddd',4)}if(i==1)for(let j=0;j<7;j++){poly([[-120+j*30,-80+rnd(j)*90],[-40+j*30,-60+rnd(j+1)*80],[-90+j*30,30+rnd(j+2)*70]],C.paper,'#998',2)}if(i==2){rr(-210,-110,420,240,6,C.paper);line(-210,-110,0,30,'#a99',3);line(210,-110,0,30,'#a99',3);text('ANTWERP',0,45,40,'#1c1812');text('DIAMOND CENTER',0,90,40,'#1c1812')}x.restore();label(nm,X,620)}))}
 if(k==3){fade(lu/.3,()=>{x.fillStyle=Math.sin(t*9)>0?'#ff4d4d22':'#4b7bff22';x.fillRect(0,0,W,H);label('POLICE CALLED',960,200,C.ice,90)})}};
S.evidence=({t,n,lu,i0})=>{const k=n-i0;x.fillStyle='#15100c';x.fillRect(0,0,W,H);glow(960,400,900,'#f2b84b33');
 if(k==0){x.save();x.translate(960,540);x.rotate(.03);dossier(-380,-430,760,860);text('INVOICE',0,-330,90,'#1c1812');fade((lu-2)/.4,()=>{text('Leonardo Notarbartolo',0,-100,64,'#1c1812','center','Inter');circ(0,-100,0);x.strokeStyle=C.red;x.lineWidth=8;x.beginPath();x.ellipse(0,-100,370,80,0,0,6.283*ease((lu-2.6)/.8));x.stroke()});x.restore();text('recreation',1830,1050,22,C.dim)}
 else{text('AND ONE MORE THING.',960,540,130*(1+lu*.03),C.white)}};
function sandwich(X,Y,s){x.save();x.translate(X,Y);x.scale(s,s);const bread=(dy)=>{x.beginPath();x.moveTo(-260,dy);x.bezierCurveTo(-250,dy-90,30,dy-110,150,dy-60);x.bezierCurveTo(110,dy-30,170,dy-10,140,dy+10);x.bezierCurveTo(190,dy+20,150,dy+50,190,dy+50);x.bezierCurveTo(0,dy+90,-250,dy+70,-260,dy);x.closePath();x.fillStyle='#d9a45b';x.fill();x.strokeStyle='#8a5a28';x.lineWidth=10;x.stroke()};bread(90);for(let i=0;i<5;i++){const a=-200+i*85;circ(a,50+(i%2)*10,58,'#a8342f','#6d1c1a',5);for(let j=0;j<5;j++)circ(a-30+rnd(i*5+j)*60,30+rnd(i+j*9)*40,6,'#f1d3c0')}bread(-10);x.restore()}
S.sandwich=({t,n,lu,i0})=>{const k=n-i0;x.fillStyle=C.bg;x.fillRect(0,0,W,H);glow(960,480,700,'#f2b84b66');
 const z=ease(lu/.25);if(k==0){sandwich(1000,500,lerp(4,1.9,z));fade((lu-1)/.3,()=>text('A HALF-EATEN SALAMI SANDWICH',960,920,90,C.gold));if(lu<.15){x.fillStyle=`rgba(255,255,255,${1-lu/.15})`;x.fillRect(0,0,W,H)}}
 else{sandwich(560,520,1.3);for(let i=0;i<46;i++){const Y=130+i*18,q=i*.35+t*2,a=1400+Math.sin(q)*150,b=1400-Math.sin(q)*150;const s=ease((lu-i*.03)/.4);fade(s,()=>{line(a,Y,b,Y,i%2?C.ice:C.gold,4);circ(a,Y,9,C.white);circ(b,Y,9,C.white)})}label('DNA',1400,1000,C.ice,50);
  fade((lu-2.8)/.3,()=>label('10 LAYERS OF SECURITY',560,180,C.white,50));fade((lu-4.6)/.3,()=>label('BEATEN BY LUNCH.',560,900,C.red,80))}};
S.arrest=({t,n,lu,i0})=>{const k=n-i0;if(k<2){building(t,.3);const p=k==0?ease(lu/5):1;person(lerp(200,860,p),590,.55);label('FEBRUARY 21, 2003',960,80,C.ice,48);if(k==1){x.fillStyle=Math.sin(t*10)>0?'rgba(255,40,40,.28)':'rgba(40,90,255,.28)';x.fillRect(0,0,W,H);person(700,590,.55,'#0d1a33',C.ice);person(1040,590,.55,'#0d1a33',C.ice);}}
 else{x.fillStyle=C.bg;x.fillRect(0,0,W,H);person(960,520,2,'#10131b',C.dim);for(let i=0;i<17;i++){const Y=ease((lu-i*.03)/.5);rr(140+i*100,-1080+1080*Y,22,1080,8,'#3a4356','#66728c',2)}
  fade((lu-.6)/.3,()=>label('LEONARDO: 10 YEARS',960,200,C.red,90));fade((lu-2.4)/.3,()=>label('3 ACCOMPLICES: 5 YEARS EACH',960,700,C.white,60));fade((lu-4)/.3,()=>label('PAROLED 2009',960,900,C.gold,70))}};
S.missing=({t,n,lu,i0})=>{const k=n-i0;x.fillStyle=C.bg;x.fillRect(0,0,W,H);grid(t);
 if(k<2){for(let i=0;i<48;i++){const X=300+(i%12)*120,Y=330+Math.floor(i/12)*150,gone=k==1&&rnd(i+4)<ease(lu/2.5)*.9;if(gone){x.save();x.setLineDash([8,8]);circ(X,Y,40,null,'#55627f',3);x.restore();text('?',X,Y,46,C.dim)}else diamond(X,Y,40,t,i)}text(k==0?'BUT HERE IS THE PART THAT SHOULD BOTHER YOU':'MOST WERE NEVER FOUND',960,150,k==0?64:96,k==0?C.white:C.red)}
 else if(k==2){dossier(160,150,1600,780);text("LEONARDO'S VERSION",960,240,80,'#1c1812');[['A diamond dealer hired him.',2.6],['Many boxes were already empty.',6],['The robbery was an insurance scam.',8.4]].forEach(([s,at],i)=>fade((lu-at)/.4,()=>text('— '+s,960,440+i*160,62,'#3b3225','center','Inter')));text('his claims, as later told to Wired magazine (paraphrased)',960,860,34,'#7a6c50','center','Inter')}
 else if(k==3){text('TRUE STORY?',960,330,170);text('OR THE LAST CON?',960,560,170,C.gold);fade((lu-1)/.4,()=>text('Experts doubt it.',960,800,60,C.dim))}
 else{person(960,500,2.4,'#05070b',C.gold);text('?',960,455,120,C.gold);label('KING OF KEYS: UNIDENTIFIED',960,130,C.gold,60);fade((lu-3)/.4,()=>label('THE FORTUNE: STILL MISSING',960,960,C.red,60))}};
S.end=({u,t})=>{vaultRoom(t,ease(u/5)*.5,true);x.fillStyle='rgba(3,4,8,.82)';x.fillRect(0,0,W,H);text('ROBBERS?',960,320,180,C.red);text('OR FALL GUYS?',960,500,180,C.gold);fade((u-2)/.4,()=>text('Tell me in the comments.',960,640,70,C.white,'center','Inter'))};

function render(t){
 WORDS=false;
 const L=TL.lines;let n=0;for(let i=0;i<L.length;i++)if(t>=L[i].a-.15)n=i;
 const sc=L[n].s;const i0=L.findIndex(l=>l.s==sc);const start=i0==0?0:L[i0].a-.15;const u=t-start,lu=Math.max(0,t-L[n].a);
 const nx=L.find((l,i)=>i>i0&&l.s!=sc);const end=nx?nx.a-.15:TL.dur;
 x.save();x.globalAlpha=1;x.fillStyle=C.bg;x.fillRect(0,0,W,H);
 const z=1+.025*clamp(u/(end-start));x.translate(960,540);x.scale(z,z);x.translate(-960,-540);
 let shot=null;for(const h of HERO){const j=L.findIndex(l=>l.text.startsWith(h[0]));const c=h[3]||1;if(j>=0&&n>=j&&n<j+c){const a=L[j].a-.15,b=L[j+c]?L[j+c].a-.15:TL.dur;shot=[h[1],(t-a)/(b-a),h[2],t-a]}}
 if(shot){x.restore();x.save();hero(shot[0],shot[1],t,lu,shot[2]);
  if(L[n].text.startsWith('Someone walked'))text('$100,000,000',960,900,150,C.gold);
  if(L[n].text.startsWith('So how did lunch')){x.fillStyle=`rgba(0,0,0,${.5*ease(lu/.6)})`;x.fillRect(0,0,W,H);text('SO HOW?',960,880,180,C.white)}if(shot[3]<.35){x.fillStyle=`rgba(0,0,0,${1-shot[3]/.35})`;x.fillRect(0,0,W,H)}}else{S[sc]({t,u,n,lu,i0,L});overlay(sc,L[n].text,lu,t)}x.restore();
 const ch=CHAPTERS[sc];if(ch)paperTitle(ch[0],ch[1],u/.45,(u-2.6)/.4);
 if(L[n].text.startsWith('A half eaten'))paperTitle('THE CLUE','Salami sandwich',(lu-.5)/.4,0);
 if(L[n].text.startsWith('Antwerp is where'))text('3D illustration',1790,1045,24,'#ffffffaa');
 // vignette + fades
 const g=x.createRadialGradient(960,540,500,960,540,1150);g.addColorStop(0,'transparent');g.addColorStop(1,'rgba(0,0,0,.6)');x.fillStyle=g;x.fillRect(0,0,W,H);
 const f=Math.max(i0==0?0:1-u/.25,1-(end-t)/.2,0);if(f>0){x.fillStyle=`rgba(0,0,0,${clamp(f)})`;x.fillRect(0,0,W,H)}
 return finish(t);
}
