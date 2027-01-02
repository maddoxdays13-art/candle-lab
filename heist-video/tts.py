import json,sys,math,hashlib,subprocess,numpy as np,soundfile as sf
from script import LINES
from say import say_for
CLIPS=sys.argv[1]   # one recorded wav per line, made by voice.py
def clip(say):return hashlib.sha1(say.encode()).hexdigest()[:16]
t=0.4;out=[np.zeros(int(24000*t))];tl=[];r=24000
for sc,text,p in LINES:
    say=say_for(text);# a touch slower than recorded, pitch unchanged
    a=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f'{CLIPS}/{clip(say)}.wav','-af','atempo=0.945','-ar',str(r),'-f','f32le','-'],capture_output=True,check=True).stdout,dtype='float32')
    gap=np.zeros(int(r*(p*.85+.27)));tl.append(dict(s=sc,text=text,say=say,a=round(t,3),b=round(t+len(a)/r,3)));out+=[a,gap];t+=(len(a)+len(gap))/r
sf.write('voice.wav',np.concatenate(out),24000)
# ---- one event list drives both the sound effects and the screen shake ----
E=[];add=lambda at,kind:E.append([round(at,3),kind])
RULES={'This sandwich':[(0,'reveal')],'Someone walked':[(.1,'door')],'emptied it':[(.1,'gems')],'So how did lunch':[(.2,'heart'),(1.1,'heart')],'A guard walks':[(2.3,'door')],'More than one':[(0,'hit'),(2.2,'thud'),(3.2,'thud')],'These people beat':[(4.2,'hit')],'This is the story':[(0,'hit')],
'Police watch':[(.2,'beep')],'Then a steel':[(.3,'ratchet')],'A key.':[(0,'click'),(1,'click'),(2,'click'),(3,'click')],'A seismic':[(0,'drill'),(2,'sonar')],
'Because Leonardo':[(.6,'whoosh'),(1.5,'scratch'),(2.2,'paper'),(2.8,'scratch')],'According to':[(.5,'beep'),(2,'beep')],'Every time a guard':[(.3,'morse')],
'He is linked':[(.6,'string')],'Not a school':[(.6,'paper'),(1.5,'paper'),(2.4,'paper'),(3.3,'paper')],'Two years of being':[(1,'stamp')],
'Speedy, an old':[(1.6,'hit')],'Before we go':[(1,'scratch')],'You are standing':[(1.5,'paper')],'Step inside':[(.6,'paper')],'And even in total':[(.8,'paper'),(1.2,'heart'),(2.2,'heart')],
'You cannot cut':[(.3,'stamp'),(2.1,'stamp'),(3.9,'stamp')],'So how would':[(.5,'scratch')],'Saturday night':[(0,'clock')],'From there':[(.2,'steps')],
'First problem':[(2.5,'alarm')],'Their answer':[(.5,'metal')],'The door could':[(0,'door')],'They covered':[(.2,'tape')],'Then the infrared':[(1.5,'steps'),(5,'click')],
'In the dark':[(.2,'clank'),(.9,'clank'),(1.5,'clank'),(2.1,'clank'),(2.7,'clank'),(3.3,'gems')],'By most counts':[(.3,'clank'),(1,'clank')],'By five thirty':[(0,'clock'),(2,'car')],
'Think about what':[(0,'paper'),(1.6,'scratch')],'Years of work':[(2.5,'thud')],'And the detectives':[(0,'paper'),(3,'paper'),(3.8,'scratch')],
'No faces':[(0,'thud'),(.8,'thud'),(1.6,'thud')],'All that was':[(0,'car')],'But first':[(1,'hit')],'The plan was':[(0,'car')],'But on the road':[(0,'heart'),(1,'heart'),(2,'heart')],
'They pulled':[(0,'brake'),(.9,'bag'),(1.4,'bag'),(1.9,'bag'),(2.4,'bag')],'Those woods':[(0,'birds'),(2.5,'birds')],'The next morning':[(0,'birds')],'Video tape':[(0,'paper'),(1,'paper'),(2,'paper')],
'He called':[(0,'siren')],'In the mess':[(0,'paper'),(2.4,'scratch')],'And one more':[(.1,'heart'),(.9,'heart')],'A half eaten':[(0,'reveal')],
'They had studied':[(0,'paper'),(.8,'paper'),(1.6,'paper'),(2.4,'paper'),(4.5,'stamp')],'But the job':[(2.6,'snip')],'The envelopes':[(0,'paper'),(1.9,'paper'),(3.8,'paper')],'One pile':[(1,'scratch')],
'Days later':[(.2,'steps')],'The police were':[(0,'stamp'),(0,'siren')],'He was sentenced':[(.6,'thud'),(1,'bars'),(2.4,'thud'),(4,'thud')],
'Most of the':[(0,'hit'),(.5,'gems')],'And years later':[(2.6,'type'),(6,'type'),(8.4,'type')],'No one has':[(1,'stamp')],'But if he':[(.2,'morse')],'Either way':[(.2,'morse')],
'But the King':[(0,'hit'),(3,'thud')],'So what do':[(0,'hit')]}
for i,l in enumerate(tl):
    end=tl[i+1]['a'] if i+1<len(tl) else t
    for s,ev in RULES.items():
        if l['text'].startswith(s):
            for off,kind in ev:
                if l['a']+off<end+.4: add(l['a']+off,kind)
    if i and l['s']!=tl[i-1]['s']: add(l['a']-.25,'whoosh')
    a=l['a']-.15 if i else 0;n=1
json.dump(dict(dur=round(t,3),lines=tl,events=sorted(E)),open('timeline.json','w'))
print(t,len(E))
