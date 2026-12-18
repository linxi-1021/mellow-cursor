"""Render an honest product showcase from the app's CUR/ANI resources.

Requires Pillow and ffmpeg on PATH. Does not record or control the desktop.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import argparse,functools,io,json,math,shutil,struct,subprocess
ROOT=Path(__file__).resolve().parents[1]
W,H,FPS,DURATION=1280,720,30,20
BG='#faf7fb';INK='#3a293b';MUTED='#7c697e';BORDER='#e9dfe9'
FONTDIR=Path('C:/Windows/Fonts')
def font(n,bold=False):return ImageFont.truetype(str(FONTDIR/('segoeuib.ttf' if bold else 'segoeui.ttf')),n)
FONTS={n:font(n) for n in (17,19,22,24,28)};TITLE=font(48,True);HEADING=font(32,True)
def chunks(b,start,end):
    while start+8<=end:
        tag=b[start:start+4];n=struct.unpack_from('<I',b,start+4)[0]
        yield tag,b[start+8:start+8+n];start+=8+n+(n%2)
@functools.lru_cache(maxsize=96)
def load(folder,name):
    b=(folder/name).read_bytes();frames=[];seconds=1
    if b[:4]!=b'RIFF':return [Image.open(io.BytesIO(b)).convert('RGBA')],seconds
    for tag,payload in chunks(b,12,len(b)):
        if tag==b'anih':seconds=struct.unpack_from('<I',payload,28)[0]/60
        elif tag==b'LIST' and payload[:4]==b'fram':frames += [Image.open(io.BytesIO(d)).convert('RGBA') for t,d in chunks(payload,4,len(payload)) if t==b'icon']
    assert frames,name
    return frames,seconds
def draw_cursor(canvas,folder,name,t,x,y,scale=1.8):
    frames,seconds=load(folder,name);im=frames[int(t/seconds)%len(frames)]
    im=im.crop((24,24,104,104));size=round(80*scale);im=im.resize((size,size),Image.Resampling.LANCZOS)
    canvas.paste(im,(round(x-size/2),round(y-size/2)),im)
def centered(d,text,x,y,f,fill=INK):
    box=d.textbbox((0,0),text,font=f);d.text((x-(box[2]-box[0])/2,y),text,font=f,fill=fill)
def card(d,box):d.rounded_rectangle(box,radius=20,fill='white',outline=BORDER,width=2)
def make_frame(t,themes,palettes):
    canvas=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(canvas)
    d.text((56,30),'MellowCursor',font=TITLE,fill=INK)
    d.text((930,52),'Soft colors. Native motion.',font=FONTS[22],fill=MUTED)
    if t<5:
        d.text((58,108),'Eight colors. Your own style.',font=HEADING,fill=INK)
        for i,(key,theme) in enumerate(palettes.items()):
            x=56+(i%4)*296;y=185+(i//4)*217;card(d,(x,y,x+280,y+196))
            draw_cursor(canvas,themes/key,'native-idle.ani',t+i*.15,x+126,y+75,2.1)
            d.ellipse((x+25,y+148,x+39,y+162),fill=theme['color'])
            d.text((x+52,y+139),theme['name'].split(' / ')[0],font=FONTS[24],fill=INK)
    elif t<11:
        palette='lavender' if t<8 else 'ocean';folder=themes/palette
        d.text((58,108),'Every interaction has its own shape.',font=HEADING,fill=INK)
        items=[('Normal','native-move-0.cur'),('Text input','role-text.cur'),('Link / button','role-hand.cur'),('Busy','role-busy.ani'),('Background work','role-working.ani'),('Precision','role-cross.cur'),('Alternate','role-up.cur'),('Resize diagonal','role-size-nwse.cur'),('Resize diagonal','role-size-nesw.cur'),('Resize horizontal','role-size-we.cur'),('Resize vertical','role-size-ns.cur'),('Move / drag','role-move.cur'),('Unavailable','role-no.cur')]
        for i,(label,file) in enumerate(items):
            x=56+(i%5)*237;y=177+(i//5)*157;card(d,(x,y,x+221,y+143))
            draw_cursor(canvas,folder,file,t,x+101,y+52,1.65);centered(d,label,x+110,y+108,FONTS[19])
    elif t<17:
        d.text((58,108),'Small details, gentle feedback.',font=HEADING,fill=INK)
        labels=['Idle sway','Press & release','Link feedback','Busy animation']
        cycle=(t-11)%2;folder=themes/'rose'
        files=['native-idle.ani','native-pressed.cur' if .5<=cycle<1 else 'native-click.ani' if 1<=cycle<1.2 else 'native-move-0.cur','role-hand-pressed.cur' if .5<=cycle<1 else 'role-hand-click.ani' if 1<=cycle<1.22 else 'role-hand.cur','role-busy.ani']
        for i,label in enumerate(labels):
            x=56+i*296;card(d,(x,218,x+280,548));draw_cursor(canvas,folder,files[i],cycle-1 if cycle>=1 else cycle,x+120,340,2.8);centered(d,label,x+140,472,FONTS[24])
        centered(d,'Idle and click effects can be turned off independently.',640,590,FONTS[24],MUTED)
    else:
        d.text((58,108),'A comfortable size for your desktop.',font=HEADING,fill=INK)
        for i,(label,scale) in enumerate([('Small',1.65),('Medium',2.2),('Large',2.75)]):
            x=128+i*350;card(d,(x,218,x+324,548));draw_cursor(canvas,themes/'mint','native-idle.ani',t,x+140,340,scale);centered(d,label,x+162,475,FONTS[28])
        centered(d,'13 states  /  8 palettes  /  custom colors',640,590,FONTS[24],MUTED)
    d.line((56,665,1224,665),fill=BORDER,width=2)
    d.text((58,679),'Rendered from the actual CUR / ANI assets. Preview enlarged for clarity.',font=FONTS[17],fill=MUTED)
    d.text((968,679),'github.com/linxi-1021',font=FONTS[17],fill=MUTED)
    return canvas
def main():
    p=argparse.ArgumentParser();p.add_argument('--themes',type=Path,default=ROOT/'build/MellowCursor/themes');p.add_argument('--ffmpeg',default=shutil.which('ffmpeg'));a=p.parse_args()
    if not a.ffmpeg:p.error('ffmpeg is required on PATH, or pass --ffmpeg')
    palettes=json.loads((a.themes/'palettes.json').read_text(encoding='utf-8'));docs=ROOT/'docs';mp4=docs/'demo.mp4'
    command=[a.ffmpeg,'-y','-hide_banner','-loglevel','warning','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(mp4)]
    proc=subprocess.Popen(command,stdin=subprocess.PIPE)
    try:
        for i in range(FPS*DURATION):
            frame=make_frame(i/FPS,a.themes,palettes)
            if i==30:frame.save(docs/'demo-poster.png')
            proc.stdin.write(frame.tobytes())
    finally:proc.stdin.close()
    if proc.wait()!=0:raise RuntimeError('Video encoding failed')
    subprocess.run([a.ffmpeg,'-y','-hide_banner','-loglevel','warning','-i',str(mp4),'-filter_complex','fps=10,scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=192[p];[b][p]paletteuse=dither=bayer:bayer_scale=3','-loop','0',str(docs/'demo.gif')],check=True)
    print('Rendered 20s MP4 and animated README preview:',mp4)
if __name__=='__main__':main()
