import numpy as np, base64, json
from PIL import Image
H={'ear':135,'shy':125,'neutral':150,'happy':128,'talk':130,'smile':170,'smug':150,'ouch':165,'grimace':120,'sniff':100}
crop={'talk':(0,140,None,None),'grimace':(24,0,None,None)}
out={}
for k,h in H.items():
    im=Image.open(f'cut2/{k}.png').convert('RGBA')
    if k in crop:
        l,t,r,b=crop[k]; im=im.crop((l,t,r or im.width,b or im.height)); im=im.crop(im.getbbox())
    w=round(im.width*h/im.height); im=im.resize((w,h),Image.LANCZOS)
    a=np.array(im); alpha=(a[...,3]>140)
    from scipy import ndimage as ndi
    lab,n=ndi.label(alpha)
    if n>1:
        sz=ndi.sum(alpha,lab,range(1,n+1)); alpha=(lab==1+int(np.argmax(sz)))
    if k=='smile':
        top=a[:int(h*0.3),:,:3].astype(int); m=top[...,2]>top[...,0]
        top[...,2]=np.where(m,np.minimum(top[...,2],top[...,0]),top[...,2]); a[:int(h*0.3),:,:3]=top
    rgb=Image.fromarray(a[...,:3])
    # slight contrast/saturation boost for retro punch
    from PIL import ImageEnhance
    rgb=ImageEnhance.Color(rgb).enhance(1.15); rgb=ImageEnhance.Contrast(rgb).enhance(1.08)
    q=rgb.quantize(colors=48,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.FLOYDSTEINBERG).convert('RGB')
    r=np.array(q); r=np.dstack([r,(alpha*255).astype(np.uint8)])
    res=Image.fromarray(r,'RGBA'); res.save(f'assets/{k}.png',optimize=True)
    out[k]=base64.b64encode(open(f'assets/{k}.png','rb').read()).decode()
    print(k,res.size,len(out[k]))
json.dump(out,open('assets/sprites.json','w'))
