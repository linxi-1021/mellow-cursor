from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageFont,ImageChops
import math,os,struct,json
from style import compose,arrow_mask
R=Path(os.environ['MELLOW_OUTPUT'])
S=4;N=128;PINK=(221,82,168);WHITE=(255,253,255)
def cur(im):
    mask=bytearray(128*16)
    for y in range(128):
        for x in range(128):
            if im.getpixel((x,y))[3]==0:mask[(127-y)*16+x//8]|=128>>(x%8)
    raw=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes('raw','BGRA')
    dib=struct.pack('<IiiHHIIiiII',40,128,256,1,32,0,len(raw)+len(mask),0,0,0,0)+raw+mask
    return struct.pack('<HHHBBBBHHII',0,2,1,128,128,0,0,56,56,len(dib),22)+dib
def chunk(tag,b):return tag+struct.pack('<I',len(b))+b+(b'\0' if len(b)%2 else b'')
def ani(name,frames):
    frames=list(frames);body=b'ACON'+chunk(b'anih',struct.pack('<9I',36,len(frames),len(frames),0,0,32,1,2,1))+chunk(b'LIST',b'fram'+b''.join(chunk(b'icon',cur(f)) for f in frames))
    (R/name).write_bytes(b'RIFF'+struct.pack('<I',len(body))+body)
def line(d,xy,width):
    xy=[(round(x*S),round(y*S)) for x,y in xy];w=round(width*S)
    d.line(xy,fill=255,width=w,joint='curve')
    for x,y in (xy[0],xy[-1]):d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=255)
def path(points):
    out=[]
    for op,*v in points:
        if op=='M' or op=='L':out.append(tuple(v))
        elif op=='C':
            x0,y0=out[-1];x1,y1,x2,y2,x3,y3=v
            for i in range(1,17):
                t=i/16;z=1-t;out.append((z**3*x0+3*z*z*t*x1+3*z*t*t*x2+t**3*x3,z**3*y0+3*z*z*t*y1+3*z*t*t*y2+t**3*y3))
    return out
def image(kind,phase=0,pressed=False):
    mask=Image.new('L',(N*S,N*S));d=ImageDraw.Draw(mask)
    if kind=='text':
        line(d,[(56,45),(56,67)],1.9)
        line(d,[(52,45),(60,45)],1.9);line(d,[(52,67),(60,67)],1.9)
    elif kind=='hand':
        p=path([('M',11,29),('L',5,21),('C',1,16,4,13,7,16),('L',10,19),('L',10,5),('C',10,1,15,1,15,5),('L',15,13),('C',17,10,20,11,20,14),('C',22,12,25,13,25,16),('C',28,14,30,17,29,21),('L',27,28),('C',26,32,16,33,13,31),('L',11,29)])
        k=.72 if pressed else .8
        p=[(56+(x-12.5)*k,56+(y-2)*k) for x,y in p]
        d.polygon([(round(x*S),round(y*S)) for x,y in p],fill=255)
    elif kind in ('busy','working'):
        cx,cy=(56,56) if kind=='busy' else (72,72);r=8 if kind=='busy' else 5
        for j in range(24):
            a=phase*2*math.pi+j*2*math.pi/32
            x,y=cx+r*math.cos(a),cy+r*math.sin(a)
            d.ellipse(((x-1.3)*S,(y-1.3)*S,(x+1.3)*S,(y+1.3)*S),fill=255)
    elif kind=='no':
        d.ellipse((46*S,46*S,66*S,66*S),outline=255,width=round(2.6*S));line(d,[(49,49),(63,63)],2.6)
    elif kind=='cross':
        for pts in [[(56,43),(56,52)],[(56,60),(56,69)],[(43,56),(52,56)],[(60,56),(69,56)]]:line(d,pts,1.9)
        d.ellipse((55*S,55*S,57*S,57*S),fill=255)
    elif kind.startswith('size') or kind=='move':
        angles={'size-we':[0],'size-ns':[90],'size-nwse':[45],'size-nesw':[-45],'move':[0,90]}[kind]
        def xy(x,y,a):
            t=math.radians(a);return (56+x*math.cos(t)-y*math.sin(t),56+x*math.sin(t)+y*math.cos(t))
        for a in angles:
            line(d,[xy(-11,0,a),xy(11,0,a)],2.5)
            for sign in (-1,1):
                pts=[xy(sign*12,0,a),xy(sign*6,-4.5,a),xy(sign*6,4.5,a)]
                d.polygon([(x*S,y*S) for x,y in pts],fill=255)
    elif kind=='up':
        line(d,[(56,67),(56,48)],2.6);d.polygon([(56*S,44*S),(50*S,52*S),(62*S,52*S)],fill=255)
    if kind=='working':mask=ImageChops.lighter(mask,arrow_mask())
    im=compose(mask)
    if kind=='hand':
        detail=ImageDraw.Draw(im)
        k=.72 if pressed else .8
        for x,y0,y1 in [(15,15,21),(20,15,21),(25,18,22)]:
            detail.line([(round((56+(x-12.5)*k)*S),round((56+(y0-2)*k)*S)),(round((56+(x-12.5)*k)*S),round((56+(y1-2)*k)*S))],fill=(184,49,135,210),width=round(.7*S))
    im=im.resize((128,128),Image.Resampling.LANCZOS)
    return im
roles=[('IBeam',32513,'text'),('Wait',32514,'busy'),('Crosshair',32515,'cross'),('UpArrow',32516,'up'),('SizeNWSE',32642,'size-nwse'),('SizeNESW',32643,'size-nesw'),('SizeWE',32644,'size-we'),('SizeNS',32645,'size-ns'),('SizeAll',32646,'move'),('No',32648,'no'),('Hand',32649,'hand'),('AppStarting',32650,'working')]
manifest=[]
for name,id,kind in roles:
    animated=kind in ('busy','working');file='role-'+kind+('.ani' if animated else '.cur')
    if animated:ani(file,(image(kind,i/32) for i in range(32)))
    else:(R/file).write_bytes(cur(image(kind)))
    manifest.append(dict(name=name,id=id,file=file,hotspot=[56,56]))
    image(kind).save(R/('role-'+kind+'.png'))
(R/'role-hand-pressed.cur').write_bytes(cur(image('hand',pressed=True)))
def hand_click_frame(i):
    im=image('hand');r=4+i*1.4
    ImageDraw.Draw(im).ellipse((56-r,56-r,56+r,56+r),outline=(245,150,210,round(90*(1-i/12))),width=1)
    return im
ani('role-hand-click.ani',(hand_click_frame(i) for i in range(12)))
(R/'roles.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
