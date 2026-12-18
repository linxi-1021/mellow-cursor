from pathlib import Path
from PIL import Image,ImageDraw
import math,os,struct
from style import arrow_mask,compose
root=Path(os.environ['MELLOW_OUTPUT'])
def frame(angle=0,pressed=False,ripple=0):
    # Use the original vector contour and the theme's shared soft shadow.
    im=compose(arrow_mask(angle,pressed)).resize((128,128),Image.Resampling.LANCZOS)
    if 0<ripple<1:
        r=5+18*ripple
        ImageDraw.Draw(im).ellipse((56-r,56-r,56+r,56+r),outline=(245,150,210,round(100*(1-ripple))),width=1)
    return im
def cur(im):
    n=128;mask=bytearray(n*n//8)
    for y in range(n):
        for x in range(n):
            if im.getpixel((x,y))[3]==0:mask[(n-1-y)*(n//8)+x//8]|=128>>(x%8)
    pixels=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes('raw','BGRA')
    dib=struct.pack('<IiiHHIIiiII',40,n,n*2,1,32,0,len(pixels)+len(mask),0,0,0,0)+pixels+mask
    return struct.pack('<HHHBBBBHHII',0,2,1,n,n,0,0,56,56,len(dib),22)+dib
def chunk(tag,b):return tag+struct.pack('<I',len(b))+b+(b'\0' if len(b)%2 else b'')
def ani(name,frames,jiffy):
    frames=list(frames)
    body=b'ACON'+chunk(b'anih',struct.pack('<9I',36,len(frames),len(frames),0,0,32,1,jiffy,1))+chunk(b'LIST',b'fram'+b''.join(chunk(b'icon',cur(im)) for im in frames))
    (root/name).write_bytes(b'RIFF'+struct.pack('<I',len(body))+body)
for angle in range(-12,13,4):(root/('native-move-'+str(angle)+'.cur')).write_bytes(cur(frame(angle)))
(root/'native-pressed.cur').write_bytes(cur(frame(pressed=True)))
ani('native-idle.ani',(frame(15*math.sin(2*math.pi*i/156)) for i in range(156)),1)
ani('native-click.ani',(frame(ripple=(i+1)/12) for i in range(12)),1)
frame().save(root/'native-preview.png')
print('Generated native cursors: 156-frame idle at 60fps, 12-frame click, 7 movement angles; hotspot (56,56)')
