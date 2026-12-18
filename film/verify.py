"""Decode the minute, check frame timing and compare the waveforms across the edit."""
import json
from pathlib import Path
import subprocess
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
film = str(ROOT/'renders/Iskra-60s.mp4')
master = str(ROOT/'renders/minute.flac')


def read(*args):
    return subprocess.check_output(list(args))


def audio(path):
    return np.frombuffer(read('ffmpeg','-v','error','-i',path,'-map','0:a:0','-vn',
                              '-t','60','-ac','1','-f','f32le','-'),dtype='<f4')


probe = json.loads(read('ffprobe','-v','error','-show_streams','-show_format','-of','json',film))
vid, aud = probe['streams']
assert (vid['codec_name'],vid['width'],vid['height']) == ('h264',1280,720)
assert vid['avg_frame_rate']=='30/1' and int(vid['nb_frames']) == 1800
assert (aud['codec_name'],aud['channels'],int(aud['sample_rate'])) == ('aac',2,44100)
for item in [vid,aud,probe['format']]:
    assert float(item['start_time']) == 0 and abs(float(item['duration'])-60)<.00001
print('1280x720 H.264, 1800 frames @ 30 fps, stereo AAC 44100 Hz, both tracks 0.000–60.000')
print('Bytes:',probe['format']['size'])
timestamps = json.loads(read('ffprobe', '-v', 'error', '-select_streams', 'v:0',
                             '-show_packets', '-show_entries', 'packet=pts', '-of', 'json', film))
num, den = map(int, vid['time_base'].split('/'))
pts = sorted(int(p['pts']) for p in timestamps['packets'])
assert len(pts) == 1800
assert all(v*num*30 == n*den for n,v in enumerate(pts))
print('All 1800 video PTS verified at n/30 s, including segment boundaries')
first = audio(master)
second = audio(film)
assert len(first)==len(second)==2646000
for t in (.08,10.,20.,34.92,47.,59.20):
    start=round(t*44100)
    a,b=[np.asarray(x[start:start+30870],dtype=float) for x in (first,second)]
    # Circular correlation over 0.7 s, then direct normalised agreement at zero.
    corr=np.fft.irfft(np.fft.rfft(b)*np.fft.rfft(a).conj())
    lag=int(np.argmax(corr))
    if lag>len(a)//2:
        lag-=len(a)
    score=np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b))
    print(f'{t:5.2f}s    lag {lag:3d} samples    correlation {score:.6f}')
    assert abs(lag)<44 and score>.95
samples=read('ffmpeg','-v','error','-xerror','-threads','3','-i',film,'-an','-vf',
             'scale=160:90:flags=area','-pix_fmt','gray','-f','rawvideo','-')
frames=np.frombuffer(samples,dtype=np.uint8).reshape(-1,90,160)
assert len(frames)==1800
deltas=np.abs(np.diff(frames.astype('i2'),axis=0)).mean((1,2))
print('Decoded RGB luminance samples:',len(frames))
print('Adjacent exact repeats at reduced size:',int((deltas==0).sum()))
print('Darkest, brightest frame means:',frames.mean((1,2)).min(),frames.mean((1,2)).max())
assert frames.mean((1,2)).min()>4
