"""Measure coarse composition and frame-to-frame differences on the same time grid."""
from pathlib import Path
import sys
import numpy as np

base = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/workspace/scratch')
def load(path, stride):
    im = np.memmap(base/path, 'u1', mode='r').reshape(-1,108,192,3)[::stride]
    assert len(im) == 360
    return im.reshape(360,18,6,32,6,3).mean((2,4),dtype=np.float32)

ref = load('minute.rgb',5)
prior = load('old360.rgb',1)
current = load('new360.rgb',1)

def err(a,b):
    return np.abs(a-b).mean((1,2,3))

old,new = err(prior,ref),err(current,ref)
print('RGB MAE, 32x18 spatial averages, 0-255. Counts refer to sampled pairs.')
print('seconds   old    new   lower/total')
for i in range(0,360,30):
    a,b=old[i:i+30],new[i:i+30]
    print(f'{i//6:02d}–{i//6+5:02d}   {a.mean():6.2f} {b.mean():6.2f}   {(b<a).sum():2d}/30')
print(f'00–60   {old.mean():6.2f} {new.mean():6.2f}  {(new<old).sum():3d}/360')
print('MAE on temporal differences between consecutive sampled frames')
for name, film in [('old',prior),('new',current)]:
    print(name, round(float(err(np.diff(film,axis=0),np.diff(ref,axis=0)).mean()),3))
print('Largest RGB errors (frame, MAE)')
for i in new.argsort()[:-13:-1]:
    print(i*5, round(float(new[i]),2))
