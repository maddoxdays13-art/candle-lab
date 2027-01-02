import json,sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
from script import LINES
D=sys.argv[1]; k=Kokoro(D+'/kokoro-v1.0.onnx',D+'/voices-v1.0.bin')
if sys.argv[2:]==['samples']:
    out=[]
    for i,(v,lang) in enumerate([('am_michael','en-us'),('am_fenrir','en-us'),('bm_george','en-gb'),('af_heart','en-us')],1):
        for t in (f"Voice number {i}.", "These people beat ten layers of security. And they were undone by something you have probably thrown away yourself."):
            a,r=k.create(t,voice=v,speed=.98,lang=lang); out+=[a,np.zeros(int(r*.6))]
    sf.write('voice_samples.wav',np.concatenate(out),r); sys.exit()
t=0.6; out=[np.zeros(int(24000*t))]; tl=[]
for sc,text,p in LINES:
    a,r=k.create(text,voice='am_michael',speed=1.0,lang='en-us')
    tl.append(dict(s=sc,text=text,a=round(t,3),b=round(t+len(a)/r,3)))
    gap=np.zeros(int(r*(p+.1))); out+=[a,gap]; t+=(len(a)+len(gap))/r
sf.write('voice.wav',np.concatenate(out),24000)
json.dump(dict(dur=round(t,3),lines=tl),open('timeline.json','w'))
print(t)
