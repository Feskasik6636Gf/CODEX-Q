"""Zero-based visual cut candidates, used for stepping through the comparison source."""
import numpy as np
src=np.memmap('/workspace/scratch/minute.rgb',dtype=np.uint8,mode='r').reshape(-1,108,192,3)
print(len(src))
diff=np.array([np.abs(a.astype('i2')-b).mean() for a,b in zip(src,src[1:])])
print(" ".join(f"{i+1}:{d:.0f}" for i,d in enumerate(diff) if d>15 and d==max(diff[max(i-3,0):i+4]) and d>np.median(diff[max(i-6,0):i+7])*1.24))
