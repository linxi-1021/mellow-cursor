// Native WinForms interaction playground used for the README desktop recording.
// All pointers are Windows system cursors, never images painted by this window.
using System;
using System.Drawing;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Windows.Forms;
class DesktopDemo:Form {
 [DllImport("user32.dll")]static extern bool SetProcessDpiAwarenessContext(IntPtr c);
 [DllImport("user32.dll")]static extern bool SetCursorPos(int x,int y);
 [DllImport("user32.dll")]static extern IntPtr GetForegroundWindow();
 [DllImport("user32.dll")]static extern IntPtr LoadCursor(IntPtr instance,IntPtr id);
 [StructLayout(LayoutKind.Sequential)]struct CI{public int Size,Flags;public IntPtr Cursor;public int X,Y;}
 [DllImport("user32.dll")]static extern bool GetCursorInfo(ref CI info);
 [DllImport("user32.dll")]static extern void mouse_event(uint flags,uint x,uint y,uint data,UIntPtr extra);
 string app,meta;
 readonly Stopwatch clock=new Stopwatch();readonly Timer timer=new Timer();
 TextBox text;Button action;Label status;Panel[] cards=new Panel[13];Button[] colors=new Button[8];
 readonly string[] names={"Normal / idle","Text input","Link / button","Busy","Background work","Precision","Alternate select","Resize NW-SE","Resize NE-SW","Resize left-right","Resize up-down","Move / drag","Unavailable"};
 readonly Cursor[] pointers={Cursors.Arrow,Cursors.IBeam,new Cursor(LoadCursor(IntPtr.Zero,new IntPtr(32649))),Cursors.WaitCursor,Cursors.AppStarting,Cursors.Cross,Cursors.UpArrow,Cursors.SizeNWSE,Cursors.SizeNESW,Cursors.SizeWE,Cursors.SizeNS,Cursors.SizeAll,Cursors.No};
 readonly string[] themes={"rose","lavender","ocean","mint","peach","sunshine","coral","graphite"};
 readonly string[] palette={"#dd52a8","#9775e7","#428fe1","#38ad96","#e88b62","#c79926","#e76578","#67728a"};
 int stage=-1,clicks=0;bool held,finished;bool[] verified=new bool[13];double stageStart;
 readonly int[] roleIds={32512,32513,32649,32514,32650,32515,32516,32642,32643,32644,32645,32646,32648};
 [STAThread]static void Main(string[] args){SetProcessDpiAwarenessContext(new IntPtr(-4));Application.EnableVisualStyles();Application.Run(new DesktopDemo(args[0],args[1]));}
 DesktopDemo(string executable,string metadata){
  app=executable;meta=metadata;AutoScaleMode=AutoScaleMode.None;Font=new Font("Segoe UI",16,GraphicsUnit.Pixel);Text="MellowCursor — Windows desktop demonstration";ClientSize=new Size(920,620);FormBorderStyle=FormBorderStyle.FixedSingle;MaximizeBox=false;TopMost=true;StartPosition=FormStartPosition.CenterScreen;BackColor=Color.FromArgb(250,247,251);
  Controls.Add(new Label{Text="MellowCursor",Font=new Font("Segoe UI",29,FontStyle.Bold,GraphicsUnit.Pixel),Location=new Point(24,16),Size=new Size(380,40)});
  Controls.Add(new Label{Text="Live Windows recording · real native system cursors",Location=new Point(26,59),Size=new Size(850,25),ForeColor=Color.DimGray});
  for(int i=0;i<8;i++){int n=i;var b=new Button{Text=themes[i],Location=new Point(24+i*110,95),Size=new Size(103,35),BackColor=ColorTranslator.FromHtml(palette[i]),ForeColor=Color.White,FlatStyle=FlatStyle.Flat};b.Click+=(s,e)=>Theme(themes[n],"large");colors[i]=b;Controls.Add(b);}
  text=new TextBox{Text="Select this text: soft colors, native motion.",Location=new Point(24,153),Size=new Size(535,34),Font=new Font("Segoe UI",20,GraphicsUnit.Pixel)};Controls.Add(text);
  action=new Button{Text="Click me · 0",Location=new Point(580,149),Size=new Size(316,43),Cursor=pointers[2]};action.Click+=(s,e)=>action.Text="Click me · "+(++clicks);Controls.Add(action);
  for(int i=0;i<13;i++){var p=new Panel{Location=new Point(24+i%5*177,221+i/5*92),Size=new Size(165,80),BackColor=Color.White,BorderStyle=BorderStyle.FixedSingle,Cursor=pointers[i]};p.Controls.Add(new Label{Text=(i+1).ToString("00")+"  "+names[i],Location=new Point(8,12),Size=new Size(151,57),Font=new Font("Segoe UI",15,GraphicsUnit.Pixel)});cards[i]=p;Controls.Add(p);}
  status=new Label{Text="Preparing recording…",Location=new Point(24,526),Size=new Size(872,40),Font=new Font("Segoe UI",21,FontStyle.Bold,GraphicsUnit.Pixel),ForeColor=Color.FromArgb(100,49,89)};Controls.Add(status);
  Controls.Add(new Label{Text="13 system states · text selection · real clicks · 8 palettes · 3 sizes",Location=new Point(24,578),Size=new Size(870,26),ForeColor=Color.DimGray});
  Shown+=(s,e)=>{var o=PointToScreen(Point.Empty);File.WriteAllText(meta,"{\"x\":"+o.X+",\"y\":"+o.Y+",\"width\":"+ClientSize.Width+",\"height\":"+ClientSize.Height+"}");timer.Interval=16;timer.Tick+=(a,b)=>Tick();timer.Start();};
  FormClosed+=(s,e)=>{if(held)mouse_event(4,0,0,0,UIntPtr.Zero);Theme("rose","medium");timer.Stop();};
 }
 void Theme(string theme,string size){var p=new ProcessStartInfo(app,"--quiet --theme "+theme+" --size "+size){UseShellExecute=false,CreateNoWindow=true,WindowStyle=ProcessWindowStyle.Hidden};using(var run=Process.Start(p))run.WaitForExit(8000);}
 void MoveTo(Control c,int dx=0,int dy=0){var p=c.PointToScreen(new Point(c.Width/2+dx,c.Height/2+dy));SetCursorPos(p.X,p.Y);}
 void Click(bool down){mouse_event(down?2u:4u,0,0,0,UIntPtr.Zero);held=down;}
 void Tick(){
  if(File.Exists(meta+".stop")){Close();return;}
  if(finished)return;
  if(!clock.IsRunning){if(!File.Exists(meta+".start"))return;clock.Start();}
  // Stop the automated interaction if the user switches to another window.
  if(GetForegroundWindow()!=Handle){if(held)Click(false);return;}
  double t=clock.Elapsed.TotalSeconds;int next;
  if(t<3)next=0;else if(t<7)next=1;else if(t<11)next=2;else if(t<37)next=3+(int)((t-11)/2);else if(t<45)next=16+(int)(t-37);else if(t<51)next=24+(int)((t-45)/2);else next=27;
  if(next!=stage){
   if(held)Click(false);stage=next;stageStart=t;
   foreach(var p in cards)p.BackColor=Color.White;
   if(stage==0){status.Text="Normal pointer · move, then pause for the idle sway";var p=PointToScreen(new Point(450,205));SetCursorPos(p.X,p.Y);}
   else if(stage==1){status.Text="Text input · select text with the real mouse";MoveTo(text,-180);}
   else if(stage==2){status.Text="Link / button · press and release feedback";MoveTo(action);}
   else if(stage>=3&&stage<16){int i=stage-3;cards[i].BackColor=Color.FromArgb(250,229,244);status.Text=(i+1)+" / 13   "+names[i];MoveTo(cards[i]);}
   else if(stage>=16&&stage<24){int i=stage-16;status.Text="Live palette switch · "+themes[i];MoveTo(colors[i]);Click(true);}
   else if(stage>=24&&stage<27){string size=new[]{"small","medium","large"}[stage-24];Theme("rose",size);status.Text="Native cursor size · "+size;MoveTo(cards[0]);}
   else if(stage==27){Theme("rose","large");status.Text="All 13 states shown · native Windows cursors, recorded on the desktop";MoveTo(cards[0]);}
  }
  if(t>=3.4&&t<4.8){if(!held)Click(true);var p=text.PointToScreen(new Point((int)(100+(t-3.4)/1.4*320),text.Height/2));SetCursorPos(p.X,p.Y);}
  else if(t>=4.8&&t<7&&held)Click(false);
  if(stage==2){double phase=(t-7)%2;bool down=phase>.5&&phase<1.1;if(down!=held)Click(down);}
  if(stage>=16&&stage<24&&held&&t-37-(stage-16)>.16)Click(false);
  if(stage>=3&&stage<16&&t-stageStart>.4){int i=stage-3;CI ci=new CI();ci.Size=Marshal.SizeOf(typeof(CI));GetCursorInfo(ref ci);verified[i]|=ci.Cursor==LoadCursor(IntPtr.Zero,new IntPtr(roleIds[i]));}
  if(t>54){int total=0;string missing="";for(int i=0;i<verified.Length;i++){if(verified[i])total++;else missing+=names[i]+";";}File.WriteAllText(meta+".finished","Verified native roles="+total+"/13; real button clicks="+clicks+"; palettes=8; sizes=3; missing="+missing);clock.Stop();finished=true;}
 }
}
