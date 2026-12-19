"""Original vector artwork. No captured application assets are required."""
from PIL import Image,ImageDraw,ImageFilter
import math
S=4;N=128;PINK=(221,82,168);WHITE=(255,255,255)
def contour():
    # Rounded cursor arrow, redrawn from the target silhouette.
    return [
        (0.00,0.00),(-0.29,0.29),(-1.17,0.29),(-1.17,0.58),(-2.04,1.17),(-2.04,2.04),
        (-2.33,2.33),(-2.33,2.91),(-2.04,3.20),(-2.04,5.83),(-1.17,6.41),(-1.17,7.87),
        (-0.87,8.16),(-0.87,9.32),(-0.58,9.32),(0.00,10.20),(0.00,12.23),(0.29,12.53),
        (0.29,13.11),(0.58,13.11),(0.87,13.40),(0.87,14.27),(1.17,14.57),(1.17,16.02),
        (1.46,16.02),(2.04,16.60),(2.04,18.06),(2.62,18.06),(2.91,18.35),(3.79,18.35),
        (4.08,18.64),(4.08,18.93),(4.66,18.93),(4.66,18.64),(4.95,18.35),(5.83,18.35),
        (6.12,18.06),(6.70,18.06),(6.70,17.19),(6.99,16.90),(6.99,15.44),(7.28,15.15),
        (7.57,15.15),(7.57,14.57),(7.87,14.27),(7.87,12.53),(8.45,11.94),(8.74,11.94),
        (8.74,11.65),(9.32,11.07),(10.20,11.07),(10.49,10.78),(10.78,10.78),(10.78,10.49),
        (11.07,10.20),(11.94,10.20),(12.23,9.90),(13.69,9.90),(13.69,9.61),(14.27,9.03),
        (14.86,9.03),(14.86,8.45),(15.15,8.16),(15.15,5.53),(14.86,5.24),(14.27,5.24),
        (13.98,4.95),(13.98,4.37),(13.11,4.37),(12.82,4.08),(12.23,4.08),(11.94,3.79),
        (11.94,3.50),(11.36,3.50),(11.07,3.20),(9.32,3.20),(8.74,2.62),(8.74,2.33),
        (7.28,2.33),(6.99,2.04),(6.12,2.04),(5.53,1.17),(3.79,1.17),(3.50,0.87),
        (2.91,0.87),(2.62,0.58),(2.62,0.29),(0.87,0.29),(0.58,0.00),(0.29,0.00),
    ]
def arrow_mask(angle=0,pressed=False):
    # Keep the tip/hotspot fixed; leave more room for the white silhouette.
    mask=Image.new('L',(N*S,N*S));a=math.radians(angle);k=.94*(.93 if pressed else 1)
    points=[((56+k*(x*math.cos(a)-y*math.sin(a)))*S,(56+k*(x*math.sin(a)+y*math.cos(a)))*S) for x,y in contour()]
    ImageDraw.Draw(mask).polygon(points,fill=255)
    return mask
_fog=Image.new('L',(N*S,N*S));ImageDraw.Draw(_fog).ellipse((33*S,33*S,79*S,79*S),fill=14)
_fog=_fog.filter(ImageFilter.GaussianBlur(9*S))
def compose(mask, fog=True):
    # Two logical pixels of white, softened at supersampling resolution.
    # All roles share this treatment, including arrow + busy-ring composites.
    outline=mask.filter(ImageFilter.MaxFilter(4*S+1)).filter(ImageFilter.GaussianBlur(.25*S))
    shadow=Image.new('L',mask.size);shadow.paste(outline,(0,3))
    shadow=shadow.filter(ImageFilter.GaussianBlur(1.5*S)).point(lambda v:round(v*.16))
    im=Image.new('RGBA',mask.size)
    layers=[(PINK,_fog)] if fog else []
    layers+=[((39,29,38),shadow),(WHITE,outline),(PINK,mask)]
    for color,alpha in layers:
        layer=Image.new('RGBA',mask.size,color+(0,));layer.putalpha(alpha);im.alpha_composite(layer)
    return im
