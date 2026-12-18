"""Opt-in recovery checks against the live Windows cursor session."""
import argparse,ctypes as c,json,os,subprocess,time
from pathlib import Path
from win_cursor import snapshot,u,w
from runtime_smoke import wait_for
u.SystemParametersInfoW.argtypes=[w.UINT,w.UINT,c.c_void_p,w.UINT]
u.CopyIcon.argtypes=[w.HANDLE];u.CopyIcon.restype=w.HANDLE
u.SetSystemCursor.argtypes=[w.HANDLE,w.DWORD]
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--exe',type=Path,required=True);parser.add_argument('--apply',action='store_true');args=parser.parse_args()
    if not args.apply:parser.error('--apply is required')
    exe=str(args.exe.resolve());baseline=snapshot();owner=None
    copy=u.CopyIcon(u.LoadCursorW(None,c.c_void_p(32513)));assert copy
    def active():return all(v[:4]==(56,56,128,128) for v in snapshot().values())
    health=Path(os.environ['LOCALAPPDATA'])/'MellowCursor/health.json'
    try:
        owner=subprocess.Popen([exe,'--quiet','--keep-running','--theme','rose','--size','medium'])
        wait_for(active,'initial theme load')
        wait_for(lambda:health.exists() and json.loads(health.read_text())['pid']==owner.pid,'initial process health',timeout=18)
        assert u.SystemParametersInfoW(0x57,0,None,0)
        wait_for(active,'complete scheme reset was not repaired')
        assert u.SetSystemCursor(copy,32513)
        wait_for(active,'single-role reset was not repaired')
        previous=owner.pid;owner.kill();owner.wait(timeout=12)
        wait_for(lambda:health.exists() and json.loads(health.read_text())['pid']!=previous,'new process did not report health',timeout=18)
        wait_for(active,'watchdog did not restart and reapply',timeout=18)
        subprocess.run([exe,'--stop'],check=True,timeout=15)
        wait_for(lambda:snapshot()==baseline,'intentional exit did not restore')
        time.sleep(2.5)
        assert snapshot()==baseline,'intentional exit unexpectedly restarted'
        print('PASS: scheme reset, individual text cursor reset, crash restart, intentional exit stays stopped')
    finally:
        subprocess.run([exe,'--stop'],timeout=15,check=False)
if __name__=='__main__':main()
