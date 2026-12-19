using System;
using System.IO;
using System.Drawing;
using System.Diagnostics;
using System.Globalization;
using System.Runtime.InteropServices;
using System.Threading;
using System.Web.Script.Serialization;
using System.Windows.Forms;
using Microsoft.Win32;
using System.Collections.Generic;
using System.Security.Cryptography;
using System.Reflection;
using Timer=System.Windows.Forms.Timer;

static class Native {
 [StructLayout(LayoutKind.Sequential)] struct IconInfo {public bool Icon;public uint X,Y;public IntPtr Mask,Color;}
 [StructLayout(LayoutKind.Sequential)] struct BitmapInfo {public int Type,Width,Height,Stride;public ushort Planes,BitsPerPixel;public IntPtr Bits;}
 [DllImport("user32.dll")] static extern bool GetIconInfo(IntPtr icon,out IconInfo info);
 [DllImport("gdi32.dll")] static extern int GetObject(IntPtr obj,int size,out BitmapInfo info);
 [DllImport("gdi32.dll")] static extern int GetBitmapBits(IntPtr bitmap,int size,byte[] bytes);
 [DllImport("gdi32.dll")] static extern bool DeleteObject(IntPtr obj);
 internal static string Fingerprint(uint role){
  IconInfo icon;if(!GetIconInfo(LoadCursor(IntPtr.Zero,new IntPtr(role)),out icon))return "missing";
  try{BitmapInfo bitmap;IntPtr image=icon.Color!=IntPtr.Zero?icon.Color:icon.Mask;if(GetObject(image,Marshal.SizeOf(typeof(BitmapInfo)),out bitmap)==0)return "missing";
   byte[] pixels=new byte[bitmap.Stride*bitmap.Height];if(GetBitmapBits(image,pixels.Length,pixels)==0)return "missing";
   using(var sha=SHA256.Create())return icon.X+":"+icon.Y+":"+bitmap.Width+":"+bitmap.Height+":"+Convert.ToBase64String(sha.ComputeHash(pixels));
  }finally{if(icon.Mask!=IntPtr.Zero)DeleteObject(icon.Mask);if(icon.Color!=IntPtr.Zero)DeleteObject(icon.Color);}
 }
 [StructLayout(LayoutKind.Sequential)] internal struct Point {public int X,Y;}
 [StructLayout(LayoutKind.Sequential)] internal struct CursorInfo {public int Size,Flags;public IntPtr Cursor;public Point Position;}
 [DllImport("user32.dll")] internal static extern bool SetProcessDpiAwarenessContext(IntPtr c);
 [DllImport("user32.dll")] internal static extern bool GetCursorPos(out Point p);
 [DllImport("user32.dll")] internal static extern short GetAsyncKeyState(int k);
 [DllImport("user32.dll")] internal static extern bool GetCursorInfo(ref CursorInfo info);
 [DllImport("user32.dll")] internal static extern IntPtr LoadCursor(IntPtr instance,IntPtr id);
 [DllImport("user32.dll",CharSet=CharSet.Unicode,SetLastError=true)] internal static extern IntPtr LoadImage(IntPtr instance,string name,uint type,int width,int height,uint flags);
 [DllImport("user32.dll",SetLastError=true)] internal static extern bool SetSystemCursor(IntPtr cursor,uint role);
 [DllImport("user32.dll")] internal static extern bool DestroyCursor(IntPtr cursor);
 [DllImport("user32.dll")] internal static extern bool SystemParametersInfo(uint a,uint b,IntPtr c,uint d);
 internal static void Restore(){SystemParametersInfo(0x57,0,IntPtr.Zero,0);}
 [DllImport("user32.dll")] internal static extern IntPtr CreateCursor(IntPtr instance,int x,int y,int width,int height,byte[] andPlane,byte[] xorPlane);
 internal static IntPtr Blank(){int w=32,b=w*w/8;var andPlane=new byte[b];for(int i=0;i<b;i++)andPlane[i]=255;return CreateCursor(IntPtr.Zero,0,0,w,w,andPlane,new byte[b]);}
 internal static IntPtr Read(string file,int pixels){var h=LoadImage(IntPtr.Zero,file,2,pixels,pixels,0x10);if(h==IntPtr.Zero)throw new System.ComponentModel.Win32Exception(Marshal.GetLastWin32Error(),"Cannot load cursor: "+Path.GetFileName(file));return h;}
}

class Preferences {
 public string Theme="rose";
 public string CustomColor="";
 public string Size="medium";
 public bool IdleAnimation=true;
 public bool ClickFeedback=true;
 public bool KeepApplied=true;
 public bool AssistantMode=false;
 public int Pixels {get{return AssistantMode?(Size=="small"?76:Size=="large"?112:92):(Size=="small"?96:Size=="large"?160:128);}}
 public static readonly string Data=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"MellowCursor");
 static string FilePath {get{return Path.Combine(Data,"settings.json");}}
 public static Preferences Load(){
  try {if(File.Exists(FilePath)){var p=new JavaScriptSerializer().Deserialize<Preferences>(File.ReadAllText(FilePath));p.Normalize();return p;}}catch{}
  return new Preferences();
 }
 public void Normalize(){
  if(Array.IndexOf(Themes.Keys,Theme)<0)Theme="rose";
  if(Size!="small"&&Size!="medium"&&Size!="large")Size="medium";
  try{if(CustomColor!="")ColorTranslator.FromHtml(CustomColor);}catch{CustomColor="";}
 }
 public void Save(){Normalize();Directory.CreateDirectory(Data);File.WriteAllText(FilePath,new JavaScriptSerializer().Serialize(this));}
}

static class Startup {
 internal static string Shortcut {get{return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Startup),"MellowCursor.lnk");}}
 internal static bool Enabled {get{
  if(!File.Exists(Shortcut))return false;
  object shell=null,link=null;
  try{shell=Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));link=shell.GetType().InvokeMember("CreateShortcut",BindingFlags.InvokeMethod,null,shell,new object[]{Shortcut});string target=(string)link.GetType().InvokeMember("TargetPath",BindingFlags.GetProperty,null,link,null);return string.Equals(target,Application.ExecutablePath,StringComparison.OrdinalIgnoreCase);}
  finally{if(link!=null)Marshal.ReleaseComObject(link);if(shell!=null)Marshal.ReleaseComObject(shell);}
 }}
 internal static void Set(bool enabled){
  if(!enabled){if(File.Exists(Shortcut))File.Delete(Shortcut);return;}
  Directory.CreateDirectory(Path.GetDirectoryName(Shortcut));object shell=null,link=null;
  try{shell=Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));link=shell.GetType().InvokeMember("CreateShortcut",BindingFlags.InvokeMethod,null,shell,new object[]{Shortcut});
   link.GetType().InvokeMember("TargetPath",BindingFlags.SetProperty,null,link,new object[]{Application.ExecutablePath});
   link.GetType().InvokeMember("Arguments",BindingFlags.SetProperty,null,link,new object[]{"--quiet"});
   link.GetType().InvokeMember("WorkingDirectory",BindingFlags.SetProperty,null,link,new object[]{AppDomain.CurrentDomain.BaseDirectory});
   link.GetType().InvokeMember("Save",BindingFlags.InvokeMethod,null,link,null);
  }finally{if(link!=null)Marshal.ReleaseComObject(link);if(shell!=null)Marshal.ReleaseComObject(shell);}
 }
 internal static void RestartAfterCrash(){
  if(!Preferences.Load().KeepApplied)return;
  string file=Path.Combine(Preferences.Data,"restart-budget.json");List<long> times;
  try{times=new JavaScriptSerializer().Deserialize<List<long>>(File.ReadAllText(file));}catch{times=new List<long>();}
  long now=DateTime.UtcNow.Ticks;times.RemoveAll(t=>now-t>TimeSpan.FromMinutes(1).Ticks);if(times.Count>=3)return;
  times.Add(now);File.WriteAllText(file,new JavaScriptSerializer().Serialize(times));Thread.Sleep(800);
  Process.Start(new ProcessStartInfo(Application.ExecutablePath,"--quiet"){UseShellExecute=false,CreateNoWindow=true,WindowStyle=ProcessWindowStyle.Hidden});
 }
}

static class Themes {
 internal static readonly string[] Keys={"rose","lavender","ocean","mint","peach","sunshine","coral","graphite"};
 internal static readonly string[] Names={"Rose Pink · 玫瑰粉","Lavender · 薰衣草","Ocean Blue · 海洋蓝","Mint Green · 薄荷绿","Peach · 蜜桃橙","Sunshine · 日光黄","Coral · 珊瑚红","Graphite · 石墨灰"};
 internal static readonly string[] Colors={"#dd52a8","#9775e7","#428fe1","#38ad96","#e88b62","#c79926","#e76578","#67728a"};
 internal static readonly uint[] Roles={32513,32514,32515,32516,32642,32643,32644,32645,32646,32648,32649,32650};
 internal static readonly string[] Files={"role-text.cur","role-busy.ani","role-cross.cur","role-up.cur","role-size-nwse.cur","role-size-nesw.cur","role-size-we.cur","role-size-ns.cur","role-move.cur","role-no.cur","role-hand.cur","role-working.ani"};
 internal static string Base {get{return Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"themes");}}
 internal static string Folder(Preferences p){
  if(p.AssistantMode)return Path.Combine(Base,"assistant");
  if(p.CustomColor=="")return Path.Combine(Base,p.Theme);
  var color=ColorTranslator.FromHtml(p.CustomColor);
  string cache=Path.Combine(Preferences.Data,"themes-v0.1.3",color.R.ToString("x2")+color.G.ToString("x2")+color.B.ToString("x2"));
  if(!File.Exists(Path.Combine(cache,"complete"))){
   Directory.CreateDirectory(cache);
   foreach(var file in Directory.GetFiles(Path.Combine(Base,"rose"))){
    string ext=Path.GetExtension(file).ToLowerInvariant();if(ext!=".cur"&&ext!=".ani")continue;
    byte[] bytes=File.ReadAllBytes(file);Recolor(bytes,color);File.WriteAllBytes(Path.Combine(cache,Path.GetFileName(file)),bytes);
   }File.WriteAllText(Path.Combine(cache,"complete"),"0.1.3");
  }return cache;
 }
 static uint U32(byte[] b,int n){return BitConverter.ToUInt32(b,n);}
 internal static void Recolor(byte[] b,Color color){
  if(b.Length<6)throw new InvalidDataException("Truncated cursor");
  if(b[0]=='R'&&b[1]=='I'&&b[2]=='F'&&b[3]=='F')Visit(b,12,b.Length,color);
  else TintCur(b,0,b.Length,color);
 }
 static void Visit(byte[] b,int pos,int end,Color color){
  while(pos+8<=end){int len=checked((int)U32(b,pos+4));int next=checked(pos+8+len);if(next>end)throw new InvalidDataException("Invalid ANI chunk");
   string tag=System.Text.Encoding.ASCII.GetString(b,pos,4);
   if(tag=="LIST")Visit(b,pos+12,next,color);
   else if(tag=="icon")TintCur(b,pos+8,len,color);
   pos=next+(len&1);
  }
 }
 static void TintCur(byte[] b,int start,int length,Color color){
  int count=BitConverter.ToUInt16(b,start+4);
  for(int frame=0;frame<count;frame++){
   int off=checked(start+(int)U32(b,start+6+frame*16+12));
   if(off+40>start+length||U32(b,off)!=40||BitConverter.ToUInt16(b,off+14)!=32)throw new InvalidDataException("Unsupported cursor bitmap");
   int width=BitConverter.ToInt32(b,off+4),height=BitConverter.ToInt32(b,off+8)/2;
   int end=checked(off+40+width*height*4);if(end>start+length)throw new InvalidDataException("Truncated cursor pixels");
   for(int p=off+40;p<end;p+=4){
    int blue=b[p],green=b[p+1],red=b[p+2];if(red-green<=25||blue-green<=15)continue;
    double mix=Math.Min(1,Math.Max(0,(253-green)/171.0)),shade=Math.Min(1,red/221.0);
    b[p]=(byte)Math.Round((253+(color.B-253)*mix)*shade);
    b[p+1]=(byte)Math.Round((253+(color.G-253)*mix)*shade);
    b[p+2]=(byte)Math.Round((253+(color.R-253)*mix)*shade);
   }
  }
 }
 internal static void Validate(){
  var assistant=Native.Read(Path.Combine(Base,"assistant","assistant.cur"),92);Native.DestroyCursor(assistant);
  foreach(string theme in Keys){string folder=Path.Combine(Base,theme);foreach(string file in Files){var h=Native.Read(Path.Combine(folder,file),128);Native.DestroyCursor(h);}
   foreach(string name in new[]{"native-move-0.cur","native-idle.ani","native-pressed.cur","native-click.ani","role-hand-pressed.cur","role-hand-click.ani"}){var h=Native.Read(Path.Combine(folder,name),128);Native.DestroyCursor(h);}
  }
 }
}

static class Program {
 internal const string StopName="Local\\MellowCursor.Stop",ReloadName="Local\\MellowCursor.Reload",ShowName="Local\\MellowCursor.Show";
 internal static string Session;
 internal static string Clean {get{return Path.Combine(Preferences.Data,"session-"+Session+".clean");}}
 [STAThread] static int Main(string[] args){
  Directory.CreateDirectory(Preferences.Data);
  if(args.Length>0&&args[0]=="--watch"){
   Session=args[2];try{Process.GetProcessById(int.Parse(args[1])).WaitForExit();}catch{}
   if(!File.Exists(Clean)){Native.Restore();Startup.RestartAfterCrash();}return 0;
  }
  if(args.Length>0&&args[0]=="--stop"){if(!Signal(StopName))Native.Restore();return 0;}
  Native.SetProcessDpiAwarenessContext(new IntPtr(-4));
  if(args.Length>0&&args[0]=="--validate"){
   try{Themes.Validate();File.WriteAllText(Path.Combine(Preferences.Data,"validation.txt"),"PASS: 8 palettes plus assistant static candidate");return 0;}catch(Exception e){Log(e);return 1;}
  }
  if(args.Length>0&&args[0]=="--recolor-test"){
   try{Color color=ColorTranslator.FromHtml(args[1]);byte[] b=File.ReadAllBytes(args[2]);Themes.Recolor(b,color);File.WriteAllBytes(args[3],b);return 0;}catch(Exception e){Log(e);return 1;}
  }
  bool first;using(var mutex=new Mutex(true,"Local\\MellowCursor",out first)){
   Preferences pref=Preferences.Load();bool changed=false,quiet=false;
   try{
    for(int i=0;i<args.Length;i++)switch(args[i]){
     case "--theme":string key=args[++i];if(Array.IndexOf(Themes.Keys,key)<0)throw new ArgumentException("Unknown theme: "+key);pref.Theme=key;pref.CustomColor="";pref.AssistantMode=false;changed=true;break;
     case "--assistant":pref.AssistantMode=true;pref.CustomColor="";changed=true;break;
     case "--color":pref.CustomColor=ColorTranslator.ToHtml(ColorTranslator.FromHtml(args[++i]));pref.AssistantMode=false;changed=true;break;
     case "--size":string size=args[++i];if(size!="small"&&size!="medium"&&size!="large")throw new ArgumentException("Unknown size: "+size);pref.Size=size;changed=true;break;
     case "--no-idle":pref.IdleAnimation=false;changed=true;break;
     case "--no-click":pref.ClickFeedback=false;changed=true;break;
     case "--keep-running":pref.KeepApplied=true;changed=true;break;
     case "--no-recovery":pref.KeepApplied=false;changed=true;break;
     case "--autostart":try{Startup.Set(true);}catch(Exception startupError){Log(startupError);}break;
     case "--no-autostart":Startup.Set(false);break;
     case "--quiet":quiet=true;break;
     default:throw new ArgumentException("Unknown argument: "+args[i]);
    }
    if(changed)pref.Save();
    if(!first){Signal(ReloadName);if(!quiet)Signal(ShowName);return 0;}
    Session=Guid.NewGuid().ToString("N");
    Application.EnableVisualStyles();Application.SetUnhandledExceptionMode(UnhandledExceptionMode.ThrowException);
    using(var stop=new EventWaitHandle(false,EventResetMode.ManualReset,StopName))
    using(var reload=new EventWaitHandle(false,EventResetMode.ManualReset,ReloadName))
    using(var show=new EventWaitHandle(false,EventResetMode.ManualReset,ShowName))
    using(var context=new CursorContext(pref,stop,reload,show,!quiet)){Application.Run(context);}
    File.WriteAllText(Clean,"restored");
    return 0;
   }catch(Exception e){Log(e);if(!quiet)MessageBox.Show(e.Message,"MellowCursor",MessageBoxButtons.OK,MessageBoxIcon.Error);return 1;}
   finally{if(first){Native.Restore();}}
  }
 }
 internal static bool Signal(string name){try{using(var e=EventWaitHandle.OpenExisting(name))e.Set();return true;}catch(WaitHandleCannotBeOpenedException){return false;}}
 internal static void Log(Exception e){File.WriteAllText(Path.Combine(Preferences.Data,"error.log"),e.ToString());}
}

class CursorContext:ApplicationContext {
 Preferences pref;
 readonly EventWaitHandle stop,reload,show;
 readonly Timer timer=new Timer();readonly Stopwatch clock=Stopwatch.StartNew();readonly NotifyIcon tray=new NotifyIcon();
 string folder,current="",handCurrent="";IntPtr hand;Native.Point previous;bool downBefore,handBefore;double moved,clickUntil,handUntil;int polls,switches;
 // A resident helper is not proof of active screen control; keep this opt-in.
 bool autoHide=false,manualHide,suspended;double detectAt;
 SettingsWindow settings;
 readonly Dictionary<uint,string> expected=new Dictionary<uint,string>();
 double checkedAt;int repairs;
 internal CursorContext(Preferences p,EventWaitHandle s,EventWaitHandle r,EventWaitHandle sh,bool open){
  pref=p;stop=s;reload=r;show=sh;
  var watch=new ProcessStartInfo(Application.ExecutablePath,"--watch "+Process.GetCurrentProcess().Id+" "+Program.Session){UseShellExecute=false,CreateNoWindow=true,WindowStyle=ProcessWindowStyle.Hidden};Process.Start(watch);
  tray.Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);tray.Text="MellowCursor · Ctrl+Alt+F12 to exit";
  var menu=new ContextMenuStrip();menu.Items.Add("Settings / 设置",null,(a,b)=>OpenSettings());
  var auto=new ToolStripMenuItem("Auto-hide during screen control / 屏幕接管时自动隐藏"){Checked=autoHide,CheckOnClick=true};auto.CheckedChanged+=(a,b)=>{autoHide=auto.Checked;UpdateSuspension();};menu.Items.Add(auto);
  var manual=new ToolStripMenuItem("Hide pointer now / 立即隐藏指针"){Checked=false,CheckOnClick=true};manual.CheckedChanged+=(a,b)=>{manualHide=manual.Checked;UpdateSuspension();};menu.Items.Add(manual);
  menu.Items.Add("Exit & restore / 退出并恢复",null,(a,b)=>ExitThread());tray.ContextMenuStrip=menu;tray.DoubleClick+=(a,b)=>OpenSettings();tray.Visible=true;
  ApplyTheme();Native.GetCursorPos(out previous);timer.Interval=12;timer.Tick+=(a,b)=>Tick();timer.Start();if(open)OpenSettings();
 }
 internal Preferences Pref {get{return pref;}}
 internal void Change(Action<Preferences> update){update(pref);pref.Save();ApplyTheme();if(suspended)HideCursors();}
 void ApplyTheme(){
  folder=Themes.Folder(pref);
  if(pref.AssistantMode){
   var candidate=Native.Read(Path.Combine(folder,"assistant.cur"),pref.Pixels);Native.DestroyCursor(candidate);
   foreach(uint role in Themes.Roles)SetRole("assistant.cur",role);
   current="";handCurrent="assistant.cur";hand=Native.LoadCursor(IntPtr.Zero,new IntPtr(32649));SetArrow("assistant.cur");moved=clock.Elapsed.TotalSeconds;return;
  }
  // Validate a complete theme before changing any system role.
  foreach(string file in Themes.Files){var h=Native.Read(Path.Combine(folder,file),pref.Pixels);Native.DestroyCursor(h);}
  foreach(string file in new[]{"native-move-0.cur","native-pressed.cur","native-idle.ani","native-click.ani","role-hand-pressed.cur","role-hand-click.ani"}){var h=Native.Read(Path.Combine(folder,file),pref.Pixels);Native.DestroyCursor(h);}
  for(int i=0;i<Themes.Roles.Length;i++)SetRole(Themes.Files[i],Themes.Roles[i]);
  current="";handCurrent="role-hand.cur";hand=Native.LoadCursor(IntPtr.Zero,new IntPtr(32649));SetArrow("native-move-0.cur");moved=clock.Elapsed.TotalSeconds;
 }
 void SetRole(string name,uint role){var h=Native.Read(Path.Combine(folder,name),pref.Pixels);if(!Native.SetSystemCursor(h,role)){Native.DestroyCursor(h);throw new System.ComponentModel.Win32Exception(Marshal.GetLastWin32Error());}expected[role]=Native.Fingerprint(role);}
 void SetArrow(string name){if(name==current)return;SetRole(name,32512);current=name;switches++;}
 bool ComputerUseActive(){
  try{foreach(var p in Process.GetProcessesByName("node"))using(p){try{string path=p.MainModule.FileName;if(path!=null&&path.IndexOf("cua_node",StringComparison.OrdinalIgnoreCase)>=0)return true;}catch{}}}catch{}
  return false;
 }
 void UpdateSuspension(){
  bool want=manualHide||(autoHide&&ComputerUseActive());if(want==suspended)return;
  suspended=want;if(suspended)HideCursors();else ApplyTheme();
 }
 void HideCursors(){
  foreach(uint role in Themes.Roles){var h=Native.Blank();if(h==IntPtr.Zero)continue;if(!Native.SetSystemCursor(h,role))Native.DestroyCursor(h);}
  var arrow=Native.Blank();if(arrow!=IntPtr.Zero&&!Native.SetSystemCursor(arrow,32512))Native.DestroyCursor(arrow);
  current="";handCurrent="";
 }
 void WriteHealth(){File.WriteAllText(Path.Combine(Preferences.Data,"health.json"),new JavaScriptSerializer().Serialize(new {pid=Process.GetCurrentProcess().Id,theme=pref.AssistantMode?"assistant":pref.CustomColor==""?pref.Theme:pref.CustomColor,pixels=pref.Pixels,size=pref.Size,backend="native-system-cursor",polls=polls,switches=switches,keepApplied=pref.KeepApplied,repairs=repairs,suspended=suspended}));}
 void Tick(){
  if(stop.WaitOne(0)||((Native.GetAsyncKeyState(0x11)&0x8000)!=0&&(Native.GetAsyncKeyState(0x12)&0x8000)!=0&&(Native.GetAsyncKeyState(0x7B)&0x8000)!=0)){ExitThread();return;}
  if(reload.WaitOne(0)){reload.Reset();pref=Preferences.Load();ApplyTheme();if(suspended)HideCursors();if(settings!=null&&!settings.IsDisposed)settings.Close();}
  if(show.WaitOne(0)){show.Reset();OpenSettings();}
  double now=clock.Elapsed.TotalSeconds;
  if(now-detectAt>0.5){detectAt=now;UpdateSuspension();}
  if(suspended){if(++polls%300==0)WriteHealth();return;}
  Native.Point point;if(!Native.GetCursorPos(out point))return;
  if(point.X!=previous.X||point.Y!=previous.Y)moved=now;previous=point;
  bool down=(Native.GetAsyncKeyState(1)&0x8000)!=0;
  var info=new Native.CursorInfo();info.Size=Marshal.SizeOf(typeof(Native.CursorInfo));Native.GetCursorInfo(ref info);
  bool handDown=down&&info.Cursor==hand;if(handBefore&&!down)handUntil=now+.22;handBefore=handDown;
  string handFile=pref.AssistantMode?"assistant.cur":pref.ClickFeedback?(handDown?"role-hand-pressed.cur":now<handUntil?"role-hand-click.ani":"role-hand.cur"):"role-hand.cur";
  if(handFile!=handCurrent){SetRole(handFile,32649);handCurrent=handFile;}
  if(downBefore&&!down)clickUntil=now+.2;downBefore=down;
  SetArrow(pref.AssistantMode?"assistant.cur":pref.ClickFeedback&&down?"native-pressed.cur":pref.ClickFeedback&&now<clickUntil?"native-click.ani":pref.IdleAnimation&&now-moved>.35?"native-idle.ani":"native-move-0.cur");
  if(pref.KeepApplied&&now-checkedAt>2){checkedAt=now;bool reset=false;foreach(var item in expected)if(Native.Fingerprint(item.Key)!=item.Value){reset=true;break;}if(reset){ApplyTheme();repairs++;}}
  if(++polls%300==0)WriteHealth();
 }
 void OpenSettings(){if(settings==null||settings.IsDisposed)settings=new SettingsWindow(this);settings.Show();settings.Activate();}
 protected override void ExitThreadCore(){timer.Stop();timer.Dispose();tray.Dispose();if(settings!=null)settings.Dispose();base.ExitThreadCore();}
}

class SettingsWindow:Form {
 readonly CursorContext context;
 internal SettingsWindow(CursorContext c){
  context=c;Text="MellowCursor";ClientSize=new Size(570,520);FormBorderStyle=FormBorderStyle.FixedDialog;MaximizeBox=false;StartPosition=FormStartPosition.CenterScreen;BackColor=Color.FromArgb(250,248,251);Font=new Font("Segoe UI",10);
  var title=new Label{Text="MellowCursor",Font=new Font("Segoe UI",23,FontStyle.Bold),AutoSize=true,Location=new Point(24,18)};Controls.Add(title);
  Controls.Add(new Label{Text="Soft colors. Native motion.  /  柔和配色，原生跟随",AutoSize=true,ForeColor=Color.DimGray,Location=new Point(27,67)});
  for(int i=0;i<Themes.Keys.Length;i++){
   int index=i;var button=new Button{Text=Themes.Names[i],Location=new Point(24+(i%2)*264,107+(i/2)*43),Size=new Size(255,35),FlatStyle=FlatStyle.Flat,BackColor=ColorTranslator.FromHtml(Themes.Colors[i]),ForeColor=Color.White};
   button.FlatAppearance.BorderSize=context.Pref.CustomColor==""&&context.Pref.Theme==Themes.Keys[i]?3:0;
   button.Click+=(a,b)=>{context.Change(p=>{p.Theme=Themes.Keys[index];p.CustomColor="";p.AssistantMode=false;});RefreshChoices();};Controls.Add(button);
  }
  var custom=new Button{Text="Custom color / 自定义颜色…",Location=new Point(24,286),Size=new Size(255,33)};custom.Click+=(a,b)=>{
   using(var dialog=new ColorDialog{FullOpen=true,Color=ColorTranslator.FromHtml(context.Pref.CustomColor==""?Themes.Colors[Array.IndexOf(Themes.Keys,context.Pref.Theme)]:context.Pref.CustomColor)})if(dialog.ShowDialog()==DialogResult.OK){context.Change(p=>{p.CustomColor=ColorTranslator.ToHtml(dialog.Color);p.AssistantMode=false;});RefreshChoices();}
  };Controls.Add(custom);
  var sizes=new ComboBox{DropDownStyle=ComboBoxStyle.DropDownList,Location=new Point(288,290),Width=255};sizes.Items.AddRange(new object[]{"Small / 小","Medium / 中","Large / 大"});sizes.SelectedIndex=context.Pref.Size=="small"?0:context.Pref.Size=="large"?2:1;sizes.SelectedIndexChanged+=(a,b)=>context.Change(p=>p.Size=new[]{"small","medium","large"}[sizes.SelectedIndex]);Controls.Add(sizes);
  var idle=new CheckBox{Name="idle",Text="Idle sway / 停留摆动",Checked=context.Pref.IdleAnimation,AutoSize=true,Location=new Point(24,336)};idle.CheckedChanged+=(a,b)=>context.Change(p=>p.IdleAnimation=idle.Checked);Controls.Add(idle);
  var clicks=new CheckBox{Name="clicks",Text="Click feedback / 点击反馈",Checked=context.Pref.ClickFeedback,AutoSize=true,Location=new Point(288,336)};clicks.CheckedChanged+=(a,b)=>context.Change(p=>p.ClickFeedback=clicks.Checked);Controls.Add(clicks);
  var startup=new CheckBox{Text="Start with Windows / 登录自启动",Checked=Startup.Enabled,AutoSize=true,Location=new Point(24,378)};bool updatingStartup=false;startup.CheckedChanged+=(a,b)=>{if(updatingStartup)return;try{Startup.Set(startup.Checked);}catch(Exception error){Program.Log(error);updatingStartup=true;startup.Checked=Startup.Enabled;updatingStartup=false;MessageBox.Show(this,"Windows denied access to the Startup folder. The cursor theme can keep running.\nWindows 拒绝写入启动文件夹；光标主题仍继续运行。请使用有权限的账户配置登录启动。","MellowCursor",MessageBoxButtons.OK,MessageBoxIcon.Information);}};Controls.Add(startup);
  var keep=new CheckBox{Text="Keep applied / 持续保持",Checked=context.Pref.KeepApplied,AutoSize=true,Location=new Point(310,378)};keep.CheckedChanged+=(a,b)=>context.Change(p=>p.KeepApplied=keep.Checked);Controls.Add(keep);
  Controls.Add(new Label{Text="Close this window to keep running in the tray.  Ctrl + Alt + F12 exits and restores.\n关闭设置后驻留托盘；按 Ctrl + Alt + F12 退出并恢复鼠标。",AutoSize=true,ForeColor=Color.DimGray,Location=new Point(24,470),Font=new Font("Segoe UI",8.5f)});
  var assistantMode=new CheckBox{Name="assistant",Text="Windows assistant / Windows 助手（静态候选）",Checked=context.Pref.AssistantMode,AutoSize=true,Location=new Point(24,418)};
  assistantMode.CheckedChanged+=(a,b)=>{if(assistantMode.Checked!=context.Pref.AssistantMode)context.Change(p=>p.AssistantMode=assistantMode.Checked);RefreshChoices();};Controls.Add(assistantMode);
  Controls.Add(new Label{Text="Candidate: unified arrow; size and hotspot are estimated. / 统一箭头；尺寸、热点为估计值。",AutoSize=true,ForeColor=Color.DimGray,Location=new Point(24,446),Font=new Font("Segoe UI",8f)});
  RefreshChoices();
  AutoScaleDimensions=new SizeF(96,96);AutoScaleMode=AutoScaleMode.Dpi;
 }
 void RefreshChoices(){
  int i=0;foreach(Control control in Controls){var button=control as Button;if(button==null||i>=8)continue;button.FlatAppearance.BorderSize=(!context.Pref.AssistantMode&&context.Pref.CustomColor==""&&context.Pref.Theme==Themes.Keys[i])?3:0;i++;}
  foreach(Control control in Controls){if(control.Name=="idle"||control.Name=="clicks")control.Enabled=!context.Pref.AssistantMode;if(control.Name=="assistant")((CheckBox)control).Checked=context.Pref.AssistantMode;}
 }
}
