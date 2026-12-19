param([Parameter(Mandatory=$true)][string]$Exe)
$ErrorActionPreference = 'Stop'
Add-Type -IgnoreWarnings -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System;
using System.Drawing;
using System.Reflection;
using System.Runtime.InteropServices;
public static class BlankCursorCheck {
 [DllImport("user32.dll")] static extern bool DrawIconEx(IntPtr dc,int x,int y,IntPtr icon,int width,int height,uint step,IntPtr brush,uint flags);
 [DllImport("user32.dll")] static extern bool DestroyCursor(IntPtr cursor);
 public static void Verify(string exe) {
  var native=Assembly.LoadFrom(exe).GetType("Native",true);
  var cursor=(IntPtr)native.GetMethod("Blank",BindingFlags.Static|BindingFlags.NonPublic).Invoke(null,null);
  if(cursor==IntPtr.Zero)throw new Exception("Blank cursor creation failed");
  try {
   foreach(var background in new[]{Color.White,Color.FromArgb(36,36,42)})
    using(var bitmap=new Bitmap(32,32)) {
     using(var graphics=Graphics.FromImage(bitmap)) {
      graphics.Clear(background);var dc=graphics.GetHdc();
      try{if(!DrawIconEx(dc,0,0,cursor,32,32,0,IntPtr.Zero,3))throw new Exception("Cursor drawing failed");}
      finally{graphics.ReleaseHdc(dc);}
     }
     for(int y=0;y<32;y++)for(int x=0;x<32;x++)
      if((bitmap.GetPixel(x,y).ToArgb()&0xffffff)!=(background.ToArgb()&0xffffff))
       throw new Exception("Hidden cursor changes background pixels");
    }
  }finally{DestroyCursor(cursor);}
 }
}
'@
[BlankCursorCheck]::Verify((Resolve-Path -LiteralPath $Exe).Path)
Write-Output 'PASS: hidden cursor leaves light and dark backgrounds unchanged'
