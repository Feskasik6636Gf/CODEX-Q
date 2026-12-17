"""Check the Blender render sequence, including silhouette clipping and frozen frames."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent


def verify(first, last):
    if not 1 <= first <= last <= 150:
        raise ValueError("Use frame numbers from 1 to 150")
    signatures = {}
    limits = {}
    for number in range(first, last+1):
        path = ROOT / "walk" / f"{number:04d}.png"
        with Image.open(path) as im:
            im.load()
            if im.size != (800, 960) or im.mode != "RGB":
                raise ValueError(f"{path} has size {im.size} and mode {im.mode}")
            data = np.asarray(im)
            signature = sha256(data).digest()
            if signature in signatures:
                raise ValueError(f"Duplicate frames {signatures[signature]} and {number}")
            signatures[signature] = number

            # The dark outline and limbs have red under 55, the deck, skyline
            # and even the deepest contact shadows remain above that value.
            ink = data[:,:,0] < 55
            if ink.sum() < 30000:
                raise ValueError(f"Missing or undersized silhouette at {number}")
            cols = np.flatnonzero(ink.any(axis=0))
            rows = np.flatnonzero(ink.any(axis=1))
            for side, gap in zip(("left","right","top","bottom"),
                                 (cols[0],799-cols[-1],rows[0],959-rows[-1])):
                if gap <= 0:
                    raise ValueError(f"Outline reaches {side} border on frame {number}")
                limits[side] = min(limits.get(side,(1000,0)),(int(gap),number))
    print(len(signatures), "distinct RGB frames, 800 x 960")
    print("Smallest outline margins in px, with frame number:", limits)


if __name__ == "__main__":
    verify(*(map(int,sys.argv[1:]) if len(sys.argv)>1 else (1,150)))
