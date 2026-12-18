"""Render a contiguous range of the film, or a sheet of specific frames."""
import subprocess
import sys
import time
from action import *

def setup(f):
    frame=Frame(f)
    if f<475:
        from arena_cut import opening, fight_beats, pole
        if f<192: opening(frame)
        elif f<330: fight_beats(frame)
        else: pole(frame)
    elif f<840:
        from city_cut import escape, catch
        if f<676:escape(frame)
        else:catch(frame)
    elif f<1055:
        from city_cut import end_match
        end_match(frame)
    elif f<1414:
        from traffic import checkout, traffic
        if f<1122:checkout(frame)
        else:traffic(frame)
    elif f<1599:
        from ending import stop
        stop(frame)
    else:
        from ending import goodbye
        goodbye(frame)
    return frame

def run():
    dest=sys.argv[1]
    start=time.monotonic()
    if dest.endswith('.jpg'):
        ids=[int(i) for i in sys.argv[2:]]
        w,h=288,162
        options=['-vf',f'tile=4x{(len(ids)+3)//4}','-q:v','2','-frames:v','1']
    else:
        if sys.argv[2]=='retakes':
            from conform import FIX
            ids=FIX
        else:
            ids=range(int(sys.argv[2]),int(sys.argv[3]))
        w,h=1280,720
        options=['-c:v','libx264','-preset','veryfast','-crf','19' if ids[0]>=1055 else '17','-threads','3',
                 '-pix_fmt','yuv420p','-movflags','+faststart']
    out=Screen(w,h)
    with subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-s',f'{w}x{h}',
           '-pix_fmt','rgb24','-framerate','30','-i','-',*options,dest],stdin=subprocess.PIPE) as enc:
        for num,f in enumerate(ids):
            sc=setup(f)
            enc.stdin.write(out.render(sc))
            if num%30==0:
                print('frame',f,'elapsed',round(time.monotonic()-start,2),flush=True)
        enc.stdin.close()
        if enc.wait()!=0:
            raise RuntimeError('video encode failed')

if __name__=='__main__':
    run()
