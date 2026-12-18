"""Record the real Windows desktop demo window using Desktop Duplication.

The capture is bounded to the demo client area; no cursor images are composited.
Start DesktopDemo.exe first and activate its window before running this script.
"""
from pathlib import Path
import argparse,json,subprocess,time
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument('--bounds',type=Path,required=True);a=p.parse_args()
    b=json.loads(a.bounds.read_text());finished=Path(str(a.bounds)+'.finished');start=Path(str(a.bounds)+'.start')
    if start.exists() or finished.exists():p.error('Use fresh demo metadata for each recording')
    output=ROOT/'docs'/'desktop-demo.mp4'
    source=f"ddagrab=framerate=30:draw_mouse=1:video_size={b['width']}x{b['height']}:offset_x={b['x']}:offset_y={b['y']}"
    filters='hwdownload,format=bgra,scale=-2:720,pad=1280:720:(ow-iw)/2:0:color=0xfaf7fb'
    proc=subprocess.Popen(['ffmpeg','-y','-hide_banner','-loglevel','warning','-f','lavfi','-i',source,'-vf',filters,'-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(output)],stdin=subprocess.PIPE)
    try:
        time.sleep(2)
        if proc.poll() is not None:raise RuntimeError('Desktop capture failed to initialize')
        start.write_text('recording')
        end=time.monotonic()+90
        while time.monotonic()<end and not finished.exists():
            if proc.poll() is not None:raise RuntimeError('Desktop capture stopped unexpectedly')
            time.sleep(.2)
        if not finished.exists():raise RuntimeError('Demo did not finish within 90 seconds')
        print(finished.read_text(),flush=True)
        proc.stdin.write(b'q\n');proc.stdin.flush();proc.wait(timeout=20)
        if proc.returncode!=0:raise RuntimeError('Recording encoding failed')
        Path(str(a.bounds)+'.stop').write_text('recording complete')
    finally:
        if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
        Path(str(a.bounds)+'.stop').write_text('recording stopped')
    assert '13/13' in finished.read_text(),'Native state coverage incomplete'
    subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-i',str(output),'-filter_complex','fps=8,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=192[p];[b][p]paletteuse=dither=bayer:bayer_scale=3','-loop','0',str(ROOT/'docs'/'desktop-demo.gif')],check=True)
    subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-ss','17','-i',str(output),'-frames:v','1',str(ROOT/'docs'/'desktop-demo-poster.png')],check=True)
    print('Recorded real Windows desktop:',output,flush=True)
if __name__=='__main__':main()
