from pathlib import Path
from PIL import Image,ImageChops,ImageDraw,ImageFont
import argparse,os,runpy,struct,json,shutil,io
PALETTES={
    'rose':('Rose Pink / 玫瑰粉','#dd52a8'),
    'lavender':('Lavender / 薰衣草','#9775e7'),
    'ocean':('Ocean Blue / 海洋蓝','#428fe1'),
    'mint':('Mint Green / 薄荷绿','#38ad96'),
    'peach':('Peach / 蜜桃橙','#e88b62'),
    'sunshine':('Sunshine / 日光黄','#c79926'),
    'coral':('Coral / 珊瑚红','#e76578'),
    'graphite':('Graphite / 石墨灰','#67728a'),
}
def recolor_cur(data,rgb):
    b=bytearray(data);count=struct.unpack_from('<H',b,4)[0]
    for i in range(count):
        off=struct.unpack_from('<I',b,6+i*16+12)[0]
        size,width,height=struct.unpack_from('<Iii',b,off)
        assert size==40 and struct.unpack_from('<H',b,off+14)[0]==32
        start=off+40;end=start+width*(height//2)*4
        im=Image.frombytes('RGBA',(width,height//2),bytes(b[start:end]),'raw','BGRA')
        r,g,bl,a=im.split()
        mask=ImageChops.multiply(ImageChops.subtract(r,g).point(lambda v:255 if v>25 else 0),ImageChops.subtract(bl,g).point(lambda v:255 if v>15 else 0))
        channels=[]
        for target in rgb:
            mixed=g.point(lambda v:round(253+(target-253)*min(1,max(0,(253-v)/171))))
            shade=r.point(lambda v:round(255*min(1,v/221)))
            channels.append(ImageChops.multiply(mixed,shade))
        tinted=Image.merge('RGBA',(*channels,a));im.paste(tinted,(0,0),mask)
        b[start:end]=im.tobytes('raw','BGRA')
    return bytes(b)
def recolor(data,rgb):
    if data[:4]!=b'RIFF':return recolor_cur(data,rgb)
    b=bytearray(data)
    def visit(start,end):
        while start+8<=end:
            tag=b[start:start+4];n=struct.unpack_from('<I',b,start+4)[0]
            if tag==b'LIST':visit(start+12,start+8+n)
            elif tag==b'icon':b[start+8:start+8+n]=recolor_cur(bytes(b[start+8:start+8+n]),rgb)
            start+=8+n+(n%2)
    visit(12,len(b));return bytes(b)

STATE_ROWS=[
    ('Normal','普通','native-move-0.cur'),
    ('Text','文字输入','role-text.cur'),
    ('Hand','链接手型','role-hand.cur'),
    ('Busy','等待','role-busy.ani'),
    ('Background','后台处理','role-working.ani'),
    ('Precision','精确选择','role-cross.cur'),
    ('Alt select','候选选择','role-up.cur'),
    ('Resize NW-SE','缩放 斜向','role-size-nwse.cur'),
    ('Resize NE-SW','缩放 反斜','role-size-nesw.cur'),
    ('Resize Left-Right','缩放 左右','role-size-we.cur'),
    ('Resize Up-Down','缩放 上下','role-size-ns.cur'),
    ('Move','移动','role-move.cur'),
    ('Unavailable','禁止','role-no.cur'),
]

def _cursor_frame(path):
    b=path.read_bytes()
    if b[:4]==b'RIFF':
        at=b.index(b'icon');length=struct.unpack_from('<I',b,at+4)[0];b=b[at+8:at+8+length]
    return Image.open(io.BytesIO(b)).convert('RGBA').crop((24,24,104,104))

STATE_SLUGS=['normal','text','hand','busy','background','precision','alt','resize-nwse','resize-nesw','resize-we','resize-ns','move','no']

def table_images(theme_folders, theme_keys, docs):
    tdir=docs/'table';tdir.mkdir(exist_ok=True)
    short={}
    for key in theme_keys:
        en,zh=PALETTES[key][0].split(' / ')
        short[key]=(en.split()[0],zh)
        sw=Image.new('RGBA',(16,16),(0,0,0,0))
        ImageDraw.Draw(sw).ellipse((1,1,15,15),fill=PALETTES[key][1])
        sw.save(tdir/f'swatch-{key}.png')
    for c,key in enumerate(theme_keys):
        for (en,zh,fname),slug in zip(STATE_ROWS,STATE_SLUGS):
            _cursor_frame(theme_folders[c]/fname).resize((56,56),Image.Resampling.LANCZOS).save(tdir/f'{key}-{slug}.png')
    L=['<table>','<thead><tr><th align="left">状态 · State</th>']
    for key in theme_keys:
        en,zh=short[key]
        L.append(f'<th align="center"><img src="docs/table/swatch-{key}.png" width="12" alt=""> {en}<br>{zh}</th>')
    L.append('</tr></thead><tbody>')
    for (en,zh,fname),slug in zip(STATE_ROWS,STATE_SLUGS):
        L.append('<tr>')
        L.append(f'<td><b>{en}</b> · {zh}</td>')
        for key in theme_keys:
            L.append(f'<td align="center"><img src="docs/table/{key}-{slug}.png" width="56" alt="{key} {en}"></td>')
        L.append('</tr>')
    L.append('</tbody></table>')
    (docs/'table.html').write_text('\n'.join(L)+'\n',encoding='utf-8')

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    output=args.output.resolve();base=output/'rose';base.mkdir(parents=True,exist_ok=True)
    shutil.copytree(Path(__file__).resolve().parents[1]/'assets'/'assistant',output/'assistant',dirs_exist_ok=True)
    os.environ['MELLOW_OUTPUT']=str(base)
    tools=Path(__file__).resolve().parent
    runpy.run_path(str(tools/'generate_arrow.py'),run_name='__main__')
    runpy.run_path(str(tools/'generate_roles.py'),run_name='__main__')
    for key,(name,hexcolor) in PALETTES.items():
        folder=output/key;folder.mkdir(exist_ok=True)
        rgb=tuple(bytes.fromhex(hexcolor[1:]))
        if key!='rose':
            for src in list(base.glob('*.cur'))+list(base.glob('*.ani')):(folder/src.name).write_bytes(recolor(src.read_bytes(),rgb))
        (folder/'theme.json').write_text(json.dumps(dict(id=key,name=name,color=hexcolor,canvas=128,hotspot=[56,56]),ensure_ascii=False,indent=2),encoding='utf-8')
    (output/'palettes.json').write_text(json.dumps({k:dict(name=v[0],color=v[1]) for k,v in PALETTES.items()},ensure_ascii=False,indent=2),encoding='utf-8')
    docs=tools.parent/'docs';docs.mkdir(exist_ok=True)
    # Compact palette swatches are source-controlled for the README.
    board=Image.new('RGB',(880,248),'#faf7fb');draw=ImageDraw.Draw(board)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
    for i,(key,(name,color)) in enumerate(PALETTES.items()):
        x=18+(i%4)*220;y=14+(i//4)*120
        draw.rounded_rectangle((x,y,x+202,y+104),radius=15,fill='white',outline='#e9e1e9')
        draw.ellipse((x+20,y+20,x+60,y+60),fill=color)
        draw.text((x+20,y+74),name.split(' / ')[0],font=font,fill='#493746')
    board.save(docs/'palettes.png')
    style=__import__('style')
    mask=style.arrow_mask()
    art=style.compose(mask,fog=False)
    x0,y0,x1,y1=mask.getbbox();pad=36
    x0=max(0,x0-pad);y0=max(0,y0-pad);x1=min(mask.size[0],x1+pad);y1=min(mask.size[1],y1+pad)
    crop=art.crop((x0,y0,x1,y1))
    size=512;inner=int(size*0.78);scale=inner/max(crop.width,crop.height)
    cw=max(1,int(crop.width*scale));ch=max(1,int(crop.height*scale))
    crop=crop.resize((cw,ch),Image.Resampling.LANCZOS)
    icon=Image.new('RGBA',(size,size),(0,0,0,0));icon.paste(crop,((size-cw)//2,(size-ch)//2),crop)
    icon.save(docs/'mellow.ico',sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])
    icon.save(docs/'mellow.png')
    stateboard=Image.new('RGB',(880,540),'#faf7fb');sd=ImageDraw.Draw(stateboard)
    states=[('Normal',base/'native-move-0.cur')]+[(r['name'],base/r['file']) for r in json.loads((base/'roles.json').read_text(encoding='utf-8'))]
    import io
    for i,(label,path) in enumerate(states):
        b=path.read_bytes()
        if b[:4]==b'RIFF':
            at=b.index(b'icon');length=struct.unpack_from('<I',b,at+4)[0];b=b[at+8:at+8+length]
        im=Image.open(io.BytesIO(b)).convert('RGBA').crop((24,24,104,104)).resize((120,120),Image.Resampling.LANCZOS)
        x=16+(i%5)*174;y=10+(i//5)*176
        sd.rounded_rectangle((x,y,x+160,y+164),radius=16,fill='white',outline='#e9e1e9')
        stateboard.paste(im,(x+20,y+1),im);sd.text((x+12,y+134),label,font=font,fill='#493746')
    stateboard.save(docs/'states.png')
    table_images([output/k for k in PALETTES],list(PALETTES.keys()),docs)
    print('Built',len(PALETTES),'palettes into',output)
if __name__=='__main__':main()
