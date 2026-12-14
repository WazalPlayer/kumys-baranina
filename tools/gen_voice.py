import json,base64,wave,io,numpy as np,lameenc
from piper import PiperVoice
PH=['Пей, дорогой!','Баранина к удаче!','Кумыс - сила степи!','Не части, уснёшь!','Ешь, не стесняйся!','Гость в дом - удача в дом!','Мясо ещё тёплое!',
'Ай, молодец!','Вот это удача!','Степь тебя любит!','Бросок что надо!','Не повезло...','Ай-яй-яй...','Ешь больше!','Удача ушла...',
'Кислый попался!','Бр-р-р!','Долью!','Ещё кумыса!','Бросай альчик!','Испытай удачу!','Бросай кость!','Садись, гость! Угощайся!','Новое блюдо!','Кость к удаче!',
'Гармония!','Ой, ты уснул! Крепок кумыс!','Ну ты и наелся!','Удача отвернулась. Приходи ещё!','Добро пожаловать!']
v=PiperVoice.load('denis.onnx')
out={}
for p in PH:
    txt=p.replace(' - ',', ').replace('...','.')
    buf=io.BytesIO()
    with wave.open(buf,'wb') as w: v.synthesize_wav(txt,w)
    buf.seek(0)
    with wave.open(buf) as w: sr=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16)
    # trim silence, normalize
    thr=400; idx=np.where(np.abs(a)>thr)[0]
    if len(idx): a=a[max(0,idx[0]-200):idx[-1]+800]
    a=(a.astype(np.float32)/max(1,np.abs(a).max())*0.9*32767).astype(np.int16)
    e=lameenc.Encoder(); e.set_bit_rate(48); e.set_in_sample_rate(sr); e.set_channels(1); e.set_quality(2)
    mp3=e.encode(a.tobytes())+e.flush()
    out[p]=base64.b64encode(mp3).decode(); print(p,len(a)/sr,len(mp3))
json.dump(out,open('../assets/voice.json','w'),ensure_ascii=False)
open('/agent/kumys/tts/test_denis.wav','wb').write(b'')
