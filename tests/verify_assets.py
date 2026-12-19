from pathlib import Path
from PIL import Image
import io,struct,json,sys
ROOT=Path(__file__).resolve().parents[1]
THEMES=ROOT/'build'/'MellowCursor'/'themes'
def chunks(b,start,end):
    while start+8<=end:
        tag=b[start:start+4];n=struct.unpack_from('<I',b,start+4)[0]
        assert start+8+n<=end
        yield tag,b[start+8:start+8+n]
        start+=8+n+(n%2)
def frames(b):
    if b[:4]!=b'RIFF':return [b]
    assert len(b)==struct.unpack_from('<I',b,4)[0]+8 and b[8:12]==b'ACON'
    header=None;result=[]
    for tag,data in chunks(b,12,len(b)):
        if tag==b'anih':header=struct.unpack('<9I',data)
        if tag==b'LIST' and data[:4]==b'fram':result += [d for t,d in chunks(data,4,len(data)) if t==b'icon']
    assert header and header[1]==header[2]==len(result) and header[7]>0
    return result
def main():
    palettes=json.loads((THEMES/'palettes.json').read_text(encoding='utf-8'))
    assert len(palettes)==8
    total=0
    for key,theme in palettes.items():
        folder=THEMES/key;roles=json.loads((THEMES/'rose'/'roles.json').read_text(encoding='utf-8'))
        paths=[folder/r['file'] for r in roles]+[folder/n for n in ['native-move-0.cur','native-idle.ani','native-pressed.cur','native-click.ani','role-hand-pressed.cur','role-hand-click.ani']]
        for path in paths:
            decoded=frames(path.read_bytes());seen=set()
            for raw in decoded:
                assert raw[:6]==struct.pack('<HHH',0,2,1)
                assert struct.unpack_from('<HH',raw,10)==(56,56)
                im=Image.open(io.BytesIO(raw)).convert('RGBA')
                assert im.size==(128,128) and im.getpixel((0,0))[3]==0
                seen.add(raw)
            if len(decoded)>1:assert len(seen)>1
            total+=1
        rgb=tuple(bytes.fromhex(theme['color'][1:]))
        im=Image.open(io.BytesIO((folder/'native-move-0.cur').read_bytes())).convert('RGBA')
        assert sum(1 for p in im.getdata() if p[:3]==rgb and p[3]>230)>10,(key,rgb)
        # Different states must remain distinguishable after recoloring.
        assert len(set((folder/r['file']).read_bytes() for r in roles))==12
    assistant=THEMES/'assistant'/'assistant.cur'
    data=assistant.read_bytes()
    assert struct.unpack_from('<HH',data,10)==(25,24)
    image=Image.open(io.BytesIO(data)).convert('RGBA')
    source=Image.open(ROOT/'assets'/'assistant'/'assistant.png').convert('RGBA')
    assert image.size==(64,64) and image.tobytes()==source.tobytes()
    assert image.getpixel((0,0))[3]==0
    print('PASS:',len(palettes),'palettes;',total,'CUR/ANI resources; plus assistant candidate RGBA and hotspot')
if __name__=='__main__':main()
