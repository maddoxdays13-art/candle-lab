# narration: Chatterbox (MIT) in a voice taken from a computer-made reference clip. Each line is checked by transcribing it.
# usage: python voice.py CLIPDIR   (finished lines are skipped, so it can be restarted)
import sys,os,re,hashlib,difflib,subprocess,numpy as np,soundfile as sf,torch
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
from script import LINES
from say import say_for
D=sys.argv[1];os.makedirs(D,exist_ok=True)
m=ChatterboxTTS.from_pretrained(device='cpu');m.prepare_conditionals(os.path.join(os.path.dirname(__file__) or '.','voice_ref.wav'),exaggeration=.55)
ear=WhisperModel('small.en',device='cpu',compute_type='int8')
NUM={'0':'zero','1':'one','2':'two','3':'three','4':'four','5':'five','10':'ten','15':'fifteen','189':'one hundred and eighty nine','109':'one hundred and nine','2003':'two thousand three','2009':'two thousand nine'}
def norm(s):
    w=re.sub(r"[^a-z0-9' ]",' ',s.lower().replace(',',"")).split()
    return ''.join(NUM.get(x,x) for x in w).replace("'",'').replace('and','')
SLOW={'A half eaten':.9,'And one more':.9,'Oh, and one':.9}
for n,(sc,text,p) in enumerate(LINES):
    say=say_for(text);out=f'{D}/{hashlib.sha1(say.encode()).hexdigest()[:16]}.wav'
    if os.path.exists(out):continue
    best=None
    for seed in (5,11,23,47):
        torch.manual_seed(seed);a=m.generate(say,exaggeration=.55,cfg_weight=.45)[0].numpy()
        loud=np.flatnonzero(np.abs(a)>.006);a=a[max(0,loud[0]-int(m.sr*.08)):loud[-1]+int(m.sr*.2)]
        sf.write(out+'.tmp.wav',a,m.sr);heard=' '.join(s.text for s in ear.transcribe(np.interp(np.arange(0,len(a),m.sr/16000),np.arange(len(a)),a).astype('float32'),language='en')[0])
        score=difflib.SequenceMatcher(None,norm(say),norm(heard)).ratio()
        if len(a)/m.sr>len(say.split())*.75+2:score-=.3      # rambling or a long dead stretch
        if best is None or score>best[0]:best=(score,a,heard)
        if score>=.92:break
    sf.write(out+'.tmp.wav',best[1],m.sr)
    tempo=next((v for s,v in SLOW.items() if say.startswith(s)),1.0)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',out+'.tmp.wav','-af',f'atempo={tempo}','-ar','24000',out],check=True);os.remove(out+'.tmp.wav')
    print(n,round(best[0],2),'|',say,'| heard:',best[2].strip(),flush=True)
print('VOICE DONE')
