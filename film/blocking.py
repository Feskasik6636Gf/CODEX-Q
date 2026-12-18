"""Shot measurements are in the 192 x 108 review grid, referenced to the head."""
from action import *

def curve(f,*keys):
    # Interpolate only inside this cut, using centred cubic tangents for in-betweens.
    times=[v[0] for v in keys]
    i=bisect_right(times,f)-1
    if i<0:return np.array(keys[0][1:],float)
    if i>=len(keys)-1:return np.array(keys[-1][1:],float)
    a,b=np.array(keys[i][1:],float),np.array(keys[i+1][1:],float)
    c=np.array(keys[max(0,i-1)][1:],float)
    d=np.array(keys[min(len(keys)-1,i+2)][1:],float)
    t=(f-times[i])/(times[i+1]-times[i])
    result=a+(b-a)*t*t*(3-2*t)+.5*t*(1-t)*((b-c)*(1-t)-(d-a)*t)
    return result.clip(np.minimum(a,b),np.maximum(a,b))

def vec(x,y,z=0):
    return (x/12.-8,4.5-y/12.,z)
def anchor(x,y,z=0):
    return T(*vec(x,y,z))

def stadium(s,horizon=65,pan=0,bank=0,focal=16):
    s.lens=(4.5-horizon/12.,focal,radians(bank),pan)
    s.room=(.21,4.27,4.,0.)
    s.box(I,0,0,-23,14,12,.02,'313759',lit=6.)

def play(s,who,headpos,arms=IDLE,lean=0,turn=0,tilt=0,face='Base',step=0,
         bend=0,air=0,rot=0,z=1,phase=None,feet=None,drop=True,**kwargs):
    x,y,width=headpos[:3]
    k=width/(13.38 if who=='i' else 13.02)
    if phase is not None:
        step=sin(phase)
    height=1.847-bend-.056*abs(step)-.079*air-(.094*abs(step) if phase is not None else 0)
    # Invert spine placement so each keyed head stays on its screen landmark.
    offset=R(rot)@T(0,height)@R(lean)@T(0,1.864)
    X0,Y0,_=vec(x,y)
    bx,by=X0-k*offset[0,3],Y0-k*offset[1,3]
    fxy=None
    if feet is not None:
        fxy=[((px/12.-8-bx)/k,(4.5-py/12.-by)/k) for px,py in feet]
    if drop and by>-4.7 and abs(rot)<32:
        shade(s,bx,by,k*.86)
    actor(s,who,bx,by,k,arms,lean,turn,tilt,face,step,phase,bend,air,rot,z,
          feet_xy=fxy,**kwargs)
    return T(bx,by,z)@R(rot)@S(k,k,min(k,2.3))@T(0,height)@R(lean)

def round_floor(s,pan,cy=51,rx=46):
    s.room=((pan-96)/12.,(cy-54)/12.,.99,0.)
    stadium(s,-1.,pan*.038,0,42)
    s.room=((pan-96)/12.,(cy-54)/12.,.99,0.)
    x,y,_=vec(pan,cy)
    s.ball(I,x,y,-7.6,rx/12.,rx/12.,.02,'8E9DBC',lit=0)
    s.ball(I,x,y,-7.5,rx/12.-.04,rx/12.-.04,.02,'586F9B',lit=0)
