"""Cut the original Foley into individual hits, scheduled on the animation frames."""
import json
import subprocess
import wave
from pathlib import Path
import numpy as np

root = Path(__file__).parent
cues = json.loads(subprocess.check_output(['node','-e', (root/'cues.js').read_text()+'\nconsole.log(JSON.stringify(cues))']))
with wave.open(str(root/'assets/foley.wav')) as source:
    assert source.getframerate()==48000 and source.getnchannels()==2
    samples = np.frombuffer(source.readframes(source.getnframes()),'<i2').reshape(-1,2).astype(float)
output = np.zeros((cues['duration']*800,2))
# Source attack locations, in milliseconds, measured in the original recording.
keys = [265,370,717,2060,11092,11264,13964,14307]
events = []
def hit(frame, attack, level, duration=52):
    start = attack*48
    sound = samples[start:start+duration*48].copy()
    sound *= np.linspace(1,0,len(sound))[:,None]**1.7
    sound *= level/np.max(abs(sound))
    index = frame*800
    output[index:index+len(sound)] += sound
    events.append(frame)

def typing(text,first,interval,level):
    for i,letter in enumerate(text):
        attack = keys[(len(events)*3+1)%len(keys)]
        hit(first+i*interval,attack,level*(.66 if letter==' ' else 1))

for code in cues['codes'][:4]:
    typing(code.get('typed',code['text']),code['first'],code['interval'],.56)
for i in range(len(cues['codes'])+1):
    hit(cues['rowFirst']+i*cues['rowInterval'],keys[i%len(keys)],.32)
for name,attack in [('chip',8513),('ink',8513),('highlight',12293),('list',10756),('select',13462),('end',13671)]:
    hit(cues[name],attack,.41,60)
for i in range(1,len(cues['codes'])+1):
    hit(cues['select']+5*i,10973,.14,40)
hit(cues['end']+7,12293,.32,55)
for flip in cues['flips']:
    for k,group in enumerate(cues['groups']):
        hit(flip['frame']+k*9,keys[(k+2)%len(keys)],.32 if k==0 else .22)
assert np.max(abs(output))<1
with wave.open(str(root/'assets/sync.wav'),'wb') as target:
    target.setparams((2,2,48000,0,'NONE','not compressed'))
    target.writeframes((output*32767).astype('<i2').tobytes())
print(len(events),'synchronized cues')
