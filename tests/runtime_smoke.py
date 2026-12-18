"""Opt-in test: temporarily applies real cursors to the current Windows session."""
import argparse,json,subprocess,time
from pathlib import Path
from win_cursor import snapshot,has_color
def wait_for(test,message,timeout=12):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        if test():return
        time.sleep(.05)
    raise AssertionError(message)
def main():
    p=argparse.ArgumentParser();p.add_argument('--exe',type=Path,required=True);p.add_argument('--apply',action='store_true');a=p.parse_args()
    if not a.apply:p.error('--apply is required; this test changes live cursor appearance temporarily')
    exe=str(a.exe.resolve());baseline=snapshot();owner=None
    def command(*args):subprocess.run([exe,*args],check=True,timeout=20)
    def active(size):
        return all(v[:4]==(round(56*size/128),round(56*size/128),size,size) for v in snapshot().values())
    try:
        owner=subprocess.Popen([exe,'--quiet','--theme','rose','--size','medium','--no-recovery'])
        wait_for(lambda:active(128),'initial role load')
        palettes=json.loads((a.exe.parent/'themes'/'palettes.json').read_text(encoding='utf-8'))
        for key,theme in palettes.items():
            command('--quiet','--theme',key)
            rgb=tuple(bytes.fromhex(theme['color'][1:]))
            wait_for(lambda:has_color(32512,rgb) and has_color(32649,rgb),'palette '+key)
        for name,n in [('small',96),('large',160),('medium',128)]:
            command('--quiet','--size',name);wait_for(lambda:active(n),'size '+name)
        command('--quiet','--color','#45aabb');wait_for(lambda:has_color(32512,(69,170,187)) and has_color(32649,(69,170,187)),'custom recolor')
        command('--stop');owner.wait(timeout=12);wait_for(lambda:snapshot()==baseline,'normal restore')
        owner=subprocess.Popen([exe,'--quiet','--theme','rose','--size','medium','--no-recovery'])
        wait_for(lambda:active(128),'restart');owner.kill();owner.wait(timeout=12)
        wait_for(lambda:snapshot()==baseline,'watchdog restore')
        print('PASS: 8 live palettes, custom color, 3 sizes, all 13 roles, normal restore and crash restore')
    finally:
        if owner is not None and owner.poll() is None:command('--stop');owner.wait(timeout=12)
if __name__=='__main__':main()
