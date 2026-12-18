"""Material substitutions for the red court outfit. Geometry is the Blender export."""
import numpy as np

# Use the measured highlight and middle tones independently of the studio look.
palette={'5940BF':'B31535','493297':'910D32','6149CD':'C01132','39277E':'820B2E',
         '352368':'6B102D','3B3043':'3A2C3D','472A4A':'442239','261A30':'27182D',
         'FFF0CE':'F4E8CE','F5EDF1':'E8E3EC','FAEEDC':'F3E9E7'}

def redress(key,mesh):
    for p,q in palette.items():
        select=np.all(np.rint(255*mesh[:,6:9])==list(bytes.fromhex(p)),axis=1)
        mesh[select,6:9]=np.array(list(bytes.fromhex(q)))/255
    if key=='cap':
        # Round out the taller side while retaining the asymmetric folded crown.
        t=np.maximum(0,mesh[:,1]-.21)
        mesh[:,1]-=t*mesh[:,0]*.35
    return mesh
