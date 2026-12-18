"""Splice selected frame ranges from the three renders and last comparison pass."""
from pathlib import Path
import subprocess as sp

RANGES = [(23,60),(77,120),(210,232),(397,450),(779,805),
          (896,940),(1074,1205),(1290,1321),(1414,1456),(1538,1585)]
FIX = [i for a,b in RANGES for i in range(a,b)]
ROOT = Path(__file__).resolve().parent.parent
FRAME = 1280*720*3//2


def decode(name,start,count):
    with sp.Popen(['ffmpeg','-v','error','-xerror','-threads','2','-ss',f'{start/30:.9f}',
                   '-i',str(ROOT/'film'/name),'-frames:v',str(count),'-pix_fmt','yuv420p',
                   '-f','rawvideo','-'], stdout=sp.PIPE) as reader:
        for _ in range(count):
            buf = reader.stdout.read(FRAME)
            if len(buf) != FRAME:
                raise RuntimeError('Incomplete frame in '+name)
            yield buf
        if reader.wait():
            raise RuntimeError('Decoder failure on '+name)


def base():
    yield from decode('arena.mp4',0,330)
    yield from decode('pickups.mp4',0,690)
    yield from decode('arena.mp4',1020,36)
    yield from decode('street.mp4',0,744)


def main():
    corrections = decode('retakes.mp4',0,len(FIX))
    ids=set(FIX)
    assert len(ids)==len(FIX) and max(ids)<1800 and FIX==sorted(FIX)
    target=ROOT/'renders'/'Iskra-60s.mp4'
    dest=Path('/workspace/scratch')/'encoded-60s.mp4'
    dest.parent.mkdir(exist_ok=True,parents=True)
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1280x720',
         '-framerate','30','-i','-','-i',str(ROOT/'renders'/'minute.flac'),
         '-map','0:v:0','-map','1:a:0','-c:v','libx264','-threads','4','-preset','veryfast',
         '-crf','17','-pix_fmt','yuv420p','-af','atrim=end_sample=2646000,asetpts=PTS-STARTPTS',
         '-c:a','aac','-b:a','256k','-ar','44100','-t','60','-movflags','+faststart',str(dest)]
    with sp.Popen(cmd,stdin=sp.PIPE) as out:
        for i,b in enumerate(base()):
            if i in ids:
                b=next(corrections)
            out.stdin.write(b)
            if i%150==0:
                print('Frame',i,flush=True)
        out.stdin.close()
        assert next(corrections,None) is None and i==1799
        if out.wait():
            raise RuntimeError('Encoder failure')
    dest.replace(target)


if __name__=='__main__':
    main()
