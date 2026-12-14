import os, json, sys
os.environ['COQUI_TOS_AGREED']='1'
os.environ['HF_HUB_DISABLE_XET']='1'
os.environ['HF_HOME']='/tmp/hfhome'
sys.path.insert(0,'/agent/kumys/tts')
from TTS.api import TTS
import soundfile as sf
import numpy as np

# phrase list: import from gen.py (PH variable) without executing piper parts
src=open('/agent/kumys/tts/gen.py',encoding='utf-8').read()
# find PH= definition
i=src.find('PH=')
j=src.find('\n',i)
# PH spans multiple lines until closing bracket; safer: exec only that assignment
import ast
ns={}
# exec only up to first PiperVoice usage: split at "v=PiperVoice"
head=src.split('v=PiperVoice')[0]
exec(head,ns)
PH=ns['PH']
print(len(PH),'phrases')

tts=TTS('tts_models/multilingual/multi-dataset/xtts_v2').to('cpu')
REF='/tmp/voice_ref.wav'

out={}
import io, wave
for idx,ph in enumerate(PH):
    wav=tts.tts(text=ph, speaker_wav=REF, language='ru')
    wav=np.array(wav,dtype=np.float32)
    # trim silence
    e=np.abs(wav); win=220
    if len(e)>win:
        env=np.convolve(e,np.ones(win)/win,'same')
        thr=env.max()*0.02
        nz=np.where(env>thr)[0]
        if len(nz): wav=wav[max(0,nz[0]-500):min(len(wav),nz[-1]+800)]
    # normalize
    wav=wav/(np.max(np.abs(wav))+1e-9)*0.78
    from scipy.signal import butter, sosfilt
    sos=butter(4,9000,'low',fs=24000,output='sos')
    wav=sosfilt(sos,wav)
    wav=wav/(np.max(np.abs(wav))+1e-9)*0.78
    import lameenc
    enc=lameenc.Encoder(); enc.set_bit_rate(64); enc.set_in_sample_rate(24000); enc.set_channels(1); enc.set_quality(2)
    mp3=bytes(enc.encode((wav*32000).astype(np.int16))+enc.flush())
    import base64
    out[ph]=base64.b64encode(mp3).decode('ascii')
    if (idx+1)%5==0:
        json.dump(out,open('/tmp/voice_clone_partial.json','w'))
        print(idx+1,'done',flush=True)

json.dump(out,open('/agent/kumys/assets/voice.json','w'))
print('TOTAL',len(out),'clips saved')
