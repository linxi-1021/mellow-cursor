import ctypes as c,hashlib
from ctypes import wintypes as w
u=c.WinDLL('user32');g=c.WinDLL('gdi32')
u.SetProcessDpiAwarenessContext.argtypes=[c.c_void_p];u.SetProcessDpiAwarenessContext(c.c_void_p(-4))
u.LoadCursorW.argtypes=[w.HINSTANCE,c.c_void_p];u.LoadCursorW.restype=w.HANDLE
u.GetIconInfo.argtypes=[w.HANDLE,c.c_void_p]
g.GetObjectW.argtypes=[w.HANDLE,c.c_int,c.c_void_p];g.DeleteObject.argtypes=[w.HANDLE]
g.GetBitmapBits.argtypes=[w.HBITMAP,w.LONG,c.c_void_p]
class Icon(c.Structure):
    _fields_=[('icon',w.BOOL),('x',w.DWORD),('y',w.DWORD),('mask',w.HBITMAP),('color',w.HBITMAP)]
class Bitmap(c.Structure):
    _fields_=[('type',w.LONG),('width',w.LONG),('height',w.LONG),('stride',w.LONG),('planes',w.WORD),('bitsPixel',w.WORD),('bits',c.c_void_p)]
ROLES=[32512,32513,32514,32515,32516,32642,32643,32644,32645,32646,32648,32649,32650]
def read(role):
    h=u.LoadCursorW(None,c.c_void_p(role));assert h
    i=Icon();assert u.GetIconInfo(h,c.byref(i))
    bitmap=i.color or i.mask;b=Bitmap();assert g.GetObjectW(bitmap,c.sizeof(b),c.byref(b))
    raw=c.create_string_buffer(b.stride*b.height);assert g.GetBitmapBits(bitmap,len(raw),raw)
    g.DeleteObject(i.mask);g.DeleteObject(i.color)
    return (i.x,i.y,b.width,b.height,hashlib.sha256(raw.raw).hexdigest()),raw.raw
def snapshot():return {role:read(role)[0] for role in ROLES}
def has_color(role,rgb):
    data=read(role)[1];target=bytes((rgb[2],rgb[1],rgb[0],255))
    return any(data[i:i+4]==target for i in range(0,len(data),4))
