import json,base64
s=open('/agent/kumys/game.template.html').read()
sp=open('/agent/kumys/assets/sprites.json').read()
f=base64.b64encode(open('/agent/kumys/assets/ps2p.ttf','rb').read()).decode()
vo=open('/agent/kumys/assets/voice.json').read()
s=s.replace('__VOICE__',vo).replace('__SPRITES__',sp).replace('__FONT__',f)
open('/agent/kumys/index.html','w').write(s); print(len(s))
