# original score and sound effects, all synthesised here (no samples, no licences)
import json,numpy as np,soundfile as sf
T=json.load(open('timeline.json'));L=T['lines'];R=24000;N=int(T['dur']*R)+R;music=np.zeros(N);fx=np.zeros(N);t=np.arange(N)/R
rng=np.random.default_rng(1)
def add(buf,at,a,g=1):
    i=max(0,int(at*R));j=min(N,i+len(a))
    if i<N:buf[i:j]+=a[:j-i]*g
def x(d):return np.arange(int(d*R))/R
sine=lambda f,d:np.sin(2*np.pi*f*x(d))
def noise(d,lo=1,hi=0):  # smoothed noise; hi>0 also removes the low end
    n=rng.standard_normal(len(x(d)));n=np.convolve(n,np.ones(lo)/lo,'same')
    return n-np.convolve(n,np.ones(hi)/hi,'same') if hi else n
env=lambda a,decay,att=200:a*np.exp(-x(len(a)/R)[:len(a)]*decay)*np.minimum(1,x(len(a)/R)[:len(a)]*att)
bell=lambda d:np.sin(np.pi*x(d)/d)**2
def boom(d=2.2):u=x(d);return np.sin(2*np.pi*(45*u+30*(1-np.exp(-u*6))/6))*np.exp(-u*2.2)+noise(d)*np.exp(-u*30)*.25
def seq(parts,d):
    o=np.zeros(int(d*R))
    for at,a in parts:
        i=int(at*R);j=min(len(o),i+len(a));o[i:j]+=a[:j-i]
    return o
click=lambda:env(noise(.03,2,30),150,3000)
ping=lambda f,d=.5:env(sine(f,d)+.4*sine(f*2.76,d),8,2000)
FX={
'swish':lambda:noise(.22,6,40)*bell(.22)*.5,'whoosh':lambda:noise(.55,14,120)*bell(.55)*1.6,
'hit':lambda:boom(1.8),'thud':lambda:env(sine(70,.35)+noise(.35,30)*2,14),
'stamp':lambda:env(sine(90,.3)+noise(.3,8)*.9,18,2000),'paper':lambda:noise(.35,2,14)*bell(.35)*(rng.random(len(x(.35)))>.35)*.7,
'scratch':lambda:noise(.6,3,18)*bell(.6)*(.6+.4*sine(23,.6))*.8,'click':click,
'ratchet':lambda:seq([(i*.09,click()) for i in range(12)],1.2),'door':lambda:env(sine(52,1.6)+noise(1.6,60)*3+.2*sine(176+0,1.6)*sine(3,1.6),1.8,8),
'beep':lambda:seq([(0,env(sine(1900,.08),10,800)),(.12,env(sine(2400,.08),10,800))],.3)*.5,
'alarm':lambda:np.sign(np.sin(2*np.pi*np.cumsum(780+220*np.sign(sine(4,1.5)))/R))*bell(1.5)**.3*.22,
'drill':lambda:(sine(190,1.2)*np.sign(sine(31,1.2))+noise(1.2,3)*.4)*bell(1.2)*.35,'sonar':lambda:env(sine(880,1.2),3.5,60)*.6,
'string':lambda:env(sine(196,.9)+.5*sine(392,.9),5,1000),'snip':lambda:seq([(0,env(noise(.06,1,8),70,3000)),(.07,env(noise(.06,1,8),70,3000)),(.09,ping(1300,.5)*.5)],.7),
'morse':lambda:seq([(at,sine(720,d)*bell(d)**.2) for at,d in zip(np.cumsum([0,.12,.12,.3,.12,.3,.12,.12,.3]),[.06,.06,.2,.06,.2,.06,.06,.2,.06])],2.2)*.3,
'heart':lambda:seq([(0,env(sine(55,.2),22)),(.22,env(sine(50,.2),22)*.7)],.5)*1.6,
'clock':lambda:seq([(i*.5,env(ping(2600 if i%2 else 2100,.06),60)) for i in range(5)],2.6)*.6,
'steps':lambda:seq([(i*.42,env(noise(.12,12)*3+sine(110,.12),30)) for i in range(5)],2.2)*.7,
'metal':lambda:env(sine(523,.9)+sine(1187,.9)*.6+sine(2003,.9)*.3,6,2000)*.6,
'tape':lambda:noise(.8,2,9)*bell(.8)*(.5+.5*np.sign(sine(47,.8)))*.8,
'clank':lambda:env(sine(310,.4)+sine(847,.4)*.6+noise(.4,3)*.8,12,3000)*.6,
'gems':lambda:seq([(rng.random()*.8,ping(2500+rng.random()*2500,.25)*.25) for _ in range(16)],1.1),
'car':lambda:(sine(58,2.2)+.5*sine(117,2.2)+noise(2.2,40)*2)*(.8+.2*sine(13,2.2))*bell(2.2)*.6,
'brake':lambda:np.sin(2*np.pi*np.cumsum(1500-500*x(.7))/R)*bell(.7)*.18+noise(.7,3,20)*bell(.7)*.4,
'bag':lambda:env(noise(.25,5,30)*1.6+sine(85,.25),16),
'birds':lambda:seq([(i*.23+rng.random()*.1,np.sin(2*np.pi*np.cumsum(3000+900*sine(14,.12)+rng.random()*800)/R)*bell(.12)*.18) for i in range(7)],2.1),
'siren':lambda:np.sin(2*np.pi*np.cumsum(850+280*sine(1.4,2.4))/R)*bell(2.4)*.2,
'bars':lambda:seq([(0,env(sine(180,1)+sine(431,1)*.5+noise(1,4)*.7,5,3000))],1),
'type':lambda:seq([(i*.085+rng.random()*.02,click()*.8) for i in range(14)],1.3),
'reveal':lambda:seq([(0,boom(2.4)),(0,ping(660,1.6)*.5),(.05,ping(990,1.6)*.35)],2.4),
}
LEVEL={'swish':.16,'whoosh':.22,'hit':.5,'thud':.4,'stamp':.6,'paper':.35,'scratch':.3,'click':.45,'reveal':.75,'birds':.5,'siren':.6,'car':.35,'alarm':.8}
for at,kind in T['events']:add(fx,at,FX[kind](),LEVEL.get(kind,.4))
# ---- music: drone plus a pulse that picks up speed in the action ----
for f,g in [(55,.5),(82.4,.22),(110.3,.12),(130.8,.07)]:music+=np.sin(2*np.pi*f*t)*g*.2*(.7+.3*np.sin(2*np.pi*t/(7+f%5)))
secs=[l for i,l in enumerate(L) if i==0 or L[i-1]['s']!=l['s']];arp=[220,261.6,329.6,261.6]
def note(f,d=.4):return sine(f,d)*np.minimum(1,x(d)*60)*np.exp(-x(d)*6)
kick=lambda:env(sine(55,.22),18)
for k,l in enumerate(secs):
    a=l['a'];b=secs[k+1]['a'] if k+1<len(secs) else T['dur'];s=l['s']
    action=s in('night','beat1','beat2','beat3','boxes','road','arrest')
    if s in('sandwich','missing','end','title','forest'):continue
    step=.25 if action else .5
    for i,u in enumerate(np.arange(a,b-.2,step)):
        add(music,u,note(arp[(i//(2 if action else 1))%4]*(1.06 if s=='road' else 1)),.055)
        if action and i%2==0:add(music,u,kick(),.35)
        if action:add(music,u+.125,env(noise(.04,1,6),90,3000),.05)
for s in('night','sandwich'):
    a=next(l for l in L if l['s']==s)['a'];u=x(1.4);add(music,a-1.5,(noise(1.4,12)*.6+np.sin(2*np.pi*(120*u+90*u*u/1.4))*.25)*(u/1.4)**2.5,.35)
v,_=sf.read('voice.wav');v=np.pad(v,(0,N-len(v)))
e=np.convolve(np.abs(v),np.ones(4800)/4800,'same');duck=np.clip(e*18,0,1)
mix=v+np.tanh(music*.9)*.5*(1-.6*duck)*.5+np.tanh(fx)*(1-.35*duck)*.6
mix/=max(1,np.abs(mix).max()/.97)
sf.write('/tmp/heist/mix.wav',mix[:int(T['dur']*R)],R)
