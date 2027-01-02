import json,sys,re,math,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
from script import LINES
D=sys.argv[1];k=Kokoro(D+'/kokoro-v1.0.onnx',D+'/voices-v1.0.bin')
# a blend of two of Kokoro's male voices reads less flat than either alone
voice=k.get_voice_style('am_michael')*.6+k.get_voice_style('am_fenrir')*.4
# how a person would actually say it (captions follow this; the visuals still key off the original line)
CONTRACT=[('does not','doesn\'t'),('did not','didn\'t'),('do not','don\'t'),('Do not','Don\'t'),('was not','wasn\'t'),('is not','isn\'t'),('could not','couldn\'t'),('cannot','can\'t'),('You are','You\'re'),('you are','you\'re'),('He is','He\'s'),('he is','he\'s'),('That is','That\'s'),('that is','that\'s'),('would have','would\'ve'),('would not','wouldn\'t'),('He would','He\'d'),('they are','they\'re'),('There is','There\'s')]
REWRITE={'Now meet':'So, meet Leonardo Notarbartolo. An Italian diamond merchant. Friendly. Totally forgettable.',
'Which means':'Which means he can stroll down there whenever he likes, smile at the guard, and take a good look around.',
'Because Leonardo':'Because here\'s the thing. Leonardo isn\'t really a diamond merchant. He\'s a thief from Turin.',
'First problem':'First problem: the magnetic field. Open that door, the two halves separate, and the alarm screams.',
'They covered it':'So they just... covered it with tape.',
'And then, there was':'And just like that, there\'s nothing left between them and the boxes.',
'The plan was simple':'Now, the plan was simple. Take every scrap from the job, and burn it somewhere far away.',
'And one more thing':'Oh, and one more thing.',
'A half eaten':'A half eaten... salami sandwich.'}
SLOW={'A half eaten':.83,'And one more':.86,'Most of the diamonds':.92,'So what do you':.95,'This is the story':.94,'But here is':.93}
FAST={'Inside, a light':1.1,'They pulled over':1.1,'In the dark':1.1,'But on the road':1.12,'No faces':1.05,'The Genius, who':1.08}
t=0.4;out=[np.zeros(int(24000*t))];tl=[]
for sc,text,p in LINES:
    key=lambda d:next((v for s,v in d.items() if text.startswith(s)),None)
    say=key(REWRITE) or text
    for a_,b_ in CONTRACT: say=say.replace(a_,b_)
    a,r=k.create(say,voice=voice,speed=key(SLOW) or key(FAST) or .98,lang='en-us',trim=False)
    # trim the silence ourselves, leaving room so soft first and last sounds are never clipped
    loud=np.flatnonzero(np.abs(a)>.004);a=a[max(0,loud[0]-int(r*.08)):loud[-1]+int(r*.22)]
    gap=np.zeros(int(r*(p*.8+.18)));tl.append(dict(s=sc,text=text,say=say,a=round(t,3),b=round(t+len(a)/r,3)));out+=[a,gap];t+=(len(a)+len(gap))/r
sf.write('voice.wav',np.concatenate(out),24000)
# ---- one event list drives both the sound effects and the screen shake ----
E=[];add=lambda at,kind:E.append([round(at,3),kind])
RULES={'A guard walks':[(2.3,'door')],'More than one':[(0,'hit'),(2.2,'thud'),(3.2,'thud')],'These people beat':[(4.2,'hit')],'This is the story':[(0,'hit')],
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
