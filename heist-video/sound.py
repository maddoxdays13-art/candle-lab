# original score and effects, synthesised (no samples, no licences)
import json,numpy as np,soundfile as sf
T=json.load(open('timeline.json'));L=T['lines'];R=24000;N=int(T['dur']*R)+R;m=np.zeros(N);t=np.arange(N)/R
rng=np.random.default_rng(1)
def add(at,a,g=1):
    i=int(at*R);j=min(N,i+len(a))
    if i<N: m[i:j]+=a[:j-i]*g
def tt(d):return np.arange(int(d*R))/R
def boom(d=2.2):x=tt(d);return np.sin(2*np.pi*(45*x+30*(1-np.exp(-x*6))/6))*np.exp(-x*2.2)+rng.standard_normal(len(x))*np.exp(-x*30)*.25
def tick():x=tt(.05);return np.sin(2*np.pi*1800*x)*np.exp(-x*140)
def beat():x=tt(.25);return np.sin(2*np.pi*58*x)*np.exp(-x*18)
def riser(d):x=tt(d);n=np.convolve(rng.standard_normal(len(x)),np.ones(12)/12,'same');return (n*.6+np.sin(2*np.pi*(120*x+90*x*x/d))*.25)*(x/d)**2.5
def note(f,d):x=tt(d);return np.sin(2*np.pi*f*x)*np.minimum(1,x*40)*np.exp(-x*3)
# drone
for f,g in [(55,.5),(82.4,.22),(110.3,.12),(130.8,.07)]: m+=np.sin(2*np.pi*f*t)*g*.22*(.7+.3*np.sin(2*np.pi*t/(7+f%5)))
first=lambda s:next(l for l in L if l['s']==s)['a']
# pulse per section
arp=[220,261.6,329.6,261.6]
secs=[l for i,l in enumerate(L) if i==0 or L[i-1]['s']!=l['s']]
for k,l in enumerate(secs):
    a=l['a'];b=secs[k+1]['a'] if k+1<len(secs) else T['dur'];s=l['s']
    if s in('night','beat1','beat2','beat3'):
        for i,x in enumerate(np.arange(a,b,.75)): add(x,beat(),.5);add(x+.22,beat(),.3);add(x+.375,tick(),.06)
    elif s in('school','puzzle','morning','hunt','layers','crew','boxes','road','forest','city','leo','replica'):
        for i,x in enumerate(np.arange(a,b,.5)): add(x,note(arp[i%4]*(1.06 if s=='road' else 1),.45),.07)
for s in ('title','crew','night','perfect','sandwich','missing','end'): add(first(s),boom(),.55)
for s in ('title','night','sandwich'): add(first(s)-1.4,riser(1.4),.35)
for l in L:
    if l['s'] in('layers',): add(l['a'],tick(),.25)
    if 'was gone' in l['text'] or 'dollars is gone' in l['text'] or 'diamond merchant. He is' in l['text'] or 'police were waiting' in l['text']: add(l['b']-.5,boom(),.5)
m=np.tanh(m*.9)*.5
v,_=sf.read('voice.wav');v=np.pad(v,(0,N-len(v)))
env=np.convolve(np.abs(v),np.ones(4800)/4800,'same');duck=1-.55*np.clip(env*18,0,1)
mix=v+m*duck*.55;mix/=max(1,np.abs(mix).max()/.97)
sf.write('/tmp/heist/mix.wav',mix[:int(T['dur']*R)],R)
