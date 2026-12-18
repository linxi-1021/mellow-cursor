"""Original vector artwork. No captured application assets are required."""
from PIL import Image,ImageDraw,ImageFilter
import math
S=4;N=128;PINK=(221,82,168);WHITE=(255,253,255)
def contour():
    points=[]
    def line(x,y):points.append((x,y))
    def curve(cx,cy,x,y):
        ax,ay=points[-1]
        for i in range(1,25):
            t=i/24;line((1-t)**2*ax+2*(1-t)*t*cx+t*t*x,(1-t)**2*ay+2*(1-t)*t*cy+t*t*y)
    line(0,0);curve(-.7,-.4,-.4,1)
    line(5,19);curve(5.7,21,6.6,19)
    line(10,11.8);curve(10.5,10.7,12,10.6)
    line(19,9);curve(21,8.7,19,7.6)
    line(0,0)
    return points
def arrow_mask(angle=0,pressed=False):
    mask=Image.new('L',(N*S,N*S));a=math.radians(angle);k=.93 if pressed else 1
    points=[((56+k*(x*math.cos(a)-y*math.sin(a)))*S,(56+k*(x*math.sin(a)+y*math.cos(a)))*S) for x,y in contour()]
    ImageDraw.Draw(mask).polygon(points,fill=255)
    return mask
_fog=Image.new('L',(N*S,N*S));ImageDraw.Draw(_fog).ellipse((33*S,33*S,79*S,79*S),fill=20)
_fog=_fog.filter(ImageFilter.GaussianBlur(9*S))
def compose(mask):
    outline=mask.filter(ImageFilter.MaxFilter(11))
    shadow=Image.new('L',mask.size);shadow.paste(outline,(0,3))
    shadow=shadow.filter(ImageFilter.GaussianBlur(5.2)).point(lambda v:round(v*.22))
    im=Image.new('RGBA',mask.size)
    for color,alpha in [((80,65,77),_fog),((30,20,28),shadow),(WHITE,outline),(PINK,mask)]:
        layer=Image.new('RGBA',mask.size,color+(0,));layer.putalpha(alpha);im.alpha_composite(layer)
    return im
