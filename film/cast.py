"""Choreography of the four principal performers in the minute."""
from draw import *
from math import atan2, degrees, pi, hypot, sqrt

skin='362B41'
ink='19142C'
milk='FFF2D7'
violet='C01132'
aqua='62EBF1'
red='CD2747'
plum='7F1CC1'
IDLE=((-.69,-.49,-.82,-1.09),(.69,-.49,.82,-1.09))
GUARD=((-1.,-.35,-.86,.32),(.42,-.44,-.06,.1))
STRIKE=((-1.09,.06,-1.79,.09),(.73,-.5,.08,-.45))
UP=((-1.,.37,-1.12,1.07),(.92,.36,1.04,1.08))
STOP=((-1.09,.10,-1.76,.35),(.67,-.55,.74,-1.09))
DODGE=((-1.,-.25,-.85,-.78),(1.,.12,1.33,.51))
JAR=((-1.,-.51,-.39,-.58),(.58,-.56,.14,-.88))
RUN=((-1.,-.37,-1.42,-.07),(1.03,-.21,.73,-.71))
SHRUG=((-1.,-.24,-1.37,.31),(.94,-.18,1.41,.39))
CROSS=((-1.,-.33,-1.54,-.24),(.28,-.39,-.31,-.03))
def mix(a,b,t):
    t=max(0,min(t,1))
    return np.asarray(a)*(1-t)+np.asarray(b)*t
def pulse(t):
    return sin(pi*max(0,min(1,t)))
def stick(s,m,a,b,r,color,edge=.016):
    dx,dy,dz=np.subtract(b,a)
    h=hypot(dx,dy)
    length=hypot(h,dz)
    q=m@T(*((np.array(a)+b)*.5))@R(degrees(atan2(-dx,dy)))@X(degrees(atan2(dz,h)))
    s.mesh('limb',q@S(r,length*.5+r*.76,r),color,edge/r)
def fist(s,m,x,y,z,gesture='fist',size=1,a=0):
    q=m@T(x,y,z)@R(a)@S(size)
    if gesture=='open':
        s.mesh('palm',q@R(177)@T(0,.12,0),'FFFFFF',-1)
        return
    s.shape('sweater',q,.018,-.005,0,.139,.153,.109,skin,.131)
    for j in range(4):
        d=.42 if j==0 and gesture=='point' else .087
        stick(s,q,(.054,.098-.062*j,.11),(-.026-d,.105-.064*j,.109),.033,skin,.006)
        s.box(q,-.023,.119-.064*j,.138,.067,.004,.004,'655570',3)
    stick(s,q,(.087,-.046,.13),(.028,.082,.144),.05,skin,.011)

def head(s,q,who,face,hue):
    if who=='i':
        s.mesh('cap',q,'FFFFFF',-1)
        s.ball(q,-.128,.362,.451,.036,.097,.02,'DD3448',0,-39,0)
        s.mesh(face,q,'FFFFFF',0,0)
        return
    s.ball(q,0,0,0,.512,.491,.48,skin,.051)
    if who=='v':
        s.ball(q,0,.29,-.03,.555,.282,.493,'4C2A80',.047)
        for i in range(4):
            s.shape('lock',q,-.38+i*.25,.468-.053*abs(2-i),-.065,.233,.271,.367,
                    ('7838B4','A679EC','8042BE','9D5CEC')[i],.082,-32+i*6)
        s.shape('block',q,0,.235,.315,.54,.046,.182,'A5E6FF',.043,6)
        for j in range(3):
            s.shape('tri',q,-.164+j*.284,.494,.184,.231,.326,.12,'8550CF',.062,-51)
        s.ball(q,.42,-.012,.236,.062,.086,.036,aqua,.10)
    elif who=='kid':
        s.shape('hat',q,0,.144,0,.575,.504,.582,'36BCBE',.054,-2)
        for face_dir in [-1,1]:
            s.box(q,0,.129,.514*face_dir,.554,.035,.033,'144652',-2)
            for d in [-1,1]:
                s.box(q,.219*d,.344,.516*face_dir,.009,.211,.012,'286676',d*9)
        s.ball(q,-.19,.326,.50,.112,.112,.022,milk,.1)
        for j in range(3):
            s.box(q,-.19,.325,.53,.016,.068,.007,'E68634',60*j)
        s.box(q,0,.129,.45,.543,.014,.03,'144652',-2)
        s.box(q,.165,.39,.56,.009,.206,.009,'16999F',8)
    elif who=='sage':
        for d in (-1,1):
            s.shape('lock',q,d*.517,.12,-.04,.123,.28,.249,'ECE2DC',.164,-d*47)
            s.ball(q,d*.146,-.194,.411,.18,.048,.067,milk,.07,-d*19)
            s.ball(q,d*.211,.157,.419,.18,.045,.036,milk,.08,d*13)
    else:
        s.shape('hat',q,0,.18,0,.539,.334,.52,hue,.039)
    for d in (-1,1):
        ang=15 if who=='v' else (-23 if who=='kid' else 6)
        s.shape('lid',q,d*.202,.013,.449,.141,.042 if face!='Blink' else .012,.029,
                'BAF5FF' if who=='v' else milk,0,d*ang,0)
    s.ball(q,0,-.199,.46,.119,.052 if face=='Talk' else .014,.018,
           aqua if who=='v' else milk,0,2,0)

def jar(s,m,scale=1):
    q=m@S(scale)
    s.shape('drum',q,0,0,0,.284,.373,.271,'90A833',.071)
    s.shape('drum',q,0,.386,0,.3,.069,.299,'EDB542',.06)
    for i in range(8):
        s.box(q,-.23+i*.066,.392,.305,.009,.037,.009,'AC632D')
    s.shape('drum',q,0,-.031,0,.292,.22,.286,'F1E5B0',.012)
    s.text(q,'PICKLES',0,-.022,.304,.235,.056,'17392F')

def bag(s,q):
    for j in range(4):
        s.shape('limb',q,.16*j-.26,.355,.03,.123,.388,.148,
                ['E39B36','A9CA49','FFCD63','6DAF36'][j],.1,22-15*j)
    s.shape('block',q,0,0,0,.414,.351,.238,'E6AF73',.042)
    s.box(q,0,.222,.249,.398,.036,.013,'FCE7AE')
    s.ball(q,0,-.034,.246,.114,.059,.018,'488953',0,39)

def actor(s,who,x,y,k,pose=IDLE,lean=0,turn=0,tilt=0,face='Base',step=0,
          phase=None,bend=0,air=0,rot=0,z=1,gesture='',carry=False,hue='4874A9',back=False,feet_xy=None,pitch=0,hand_angle=0,scooter_front=False,hidden_arm=None):
    # Actor origin is between the soles. Local positive Y runs up the spine.
    q=T(x,y,z)@R(rot)@S(k,k,min(k,2.3))
    coat={'i':violet,'v':plum,'kid':'E9B832','sage':'EEE0B6'}.get(who,hue)
    feet=[]
    if phase is not None:
        step=sin(phase)
        bend+=.094*abs(step)
    for d in (-1,1):
        raise_by=(max(0.,d*cos(phase))**2*.34 if phase is not None else 0)
        fx=d*(.308+.49*step)+air*(.44 if d==1 else -.19)
        fy=.155+raise_by+air*(.22 if d==-1 else .58)
        feet.append((fx,fy,.13*d))
    if feet_xy is not None:
        feet=[(fx,fy,.13*d) for d,(fx,fy) in zip((-1,1),feet_xy)]
    root=1.847-bend-.056*abs(step)-.079*air
    for d,(fx,fy,fz) in zip((-1,1),feet):
        hx=.269*d
        l=min(1.765,hypot(fx-hx,root-fy))
        reach=sqrt(max(.005,.883**2-.25*l*l))
        knee=((fx+hx)*.5+reach*(.86 if turn>28 else (-.86 if turn<-28 else d*.62)),
              (root+fy)*.5+(.22 if air else 0),fz+.192)
        stick(s,q,(hx,root+.09,0),knee,.118,'272338',.023)
        stick(s,q,knee,(fx,fy,fz),.111,'282439',.022)
        a=Y(turn+d*18)
        boot=q@T(fx,fy-.024,fz+.07)@a@R(-air*18.)
        if who in ('i','v','kid'):
            s.mesh('sneaker',boot,'FFFFFF',-1.)
        else:
            s.shape('sweater',boot,0.,0.,.051,.211,.119,.31,
                    '2B796E' if who=='sage' else milk,.082)
            s.shape('sweater',boot,0.,-.079,.064,.189,.045,.33,'C3A476',.024)
    body=q@T(0,root,0)@R(lean)
    stick(s,body,(0,1.07,0),(0,1.55,0),.132,skin)
    torso=body@T(0,.57,0)@Y(180 if back else turn*.67)
    if who=='i':
        s.mesh('hood',torso,'FFFFFF',-1)
    else:
        s.shape('sweater',torso,0,0,0,.503,.733,.345,coat,.044)
        if not back:
            if who=='sage':
                for d in [-1,1]:
                    s.box(torso,0,.114,.37,.059,.565,.02,'237463',d*31)
                s.box(torso,0,-.4,.37,.44,.078,.02,'279784')
            else:
                for d in (-1,1):
                    s.box(torso,.109*d,.3,.361,.017,.197,.018,milk,3*d)
                s.box(torso,0,-.39,.361,.239,.012,.01,'43325B')
                for d in (-1,1):
                    s.box(torso,d*.191,-.266,.358,.012,.118,.012,'543085',d*26)
                    s.box(torso,d*.108,.129,.381,.022,.038,.021,'EEE3D3')
    neck=body@T(.0,1.864,.01)@R(tilt)@Y(180 if back else turn)@X(pitch+2)
    head(s,neck,who,face,hue)
    if carry:
        jar(s,body@T(.191,.236,.613))
    if who=='sage':
        bag(s,body@T(.42,.59,.57))
    for j,(d,(ex,ey,wx,wy)) in enumerate(zip((-1,1),pose)):
        if j==hidden_arm:continue
        if carry and j==1 and wy<0:
            ex,ey,wx,wy=.707,-.553,.356,-.834
        a=body@T(0,1.,0)
        elbow=(ex,ey,.13)
        stick(s,a,(d*.448,0,0),elbow,.174,coat,.022)
        wz=.455 if abs(wx)>.59 else .81
        stick(s,a,elbow,(wx,wy,wz),.159,coat,.021)
        mode=gesture if j==0 else ''
        if gesture=='right palm':
            mode='open' if j==1 else ''
        if gesture=='left up':mode='open' if j==0 else ''
        if who=='sage' and j==1:
            mode=''
        fist(s,a,wx,wy,wz+.103,mode,1.055,(-12 if mode=='point' else hand_angle))
    if who=='kid' and scooter_front:
        stick(s,q,(-.058,.143,.75),(-.058,2.371,.75),.061,'3399A6')
        stick(s,q,(-.541,2.354,.754),(.411,2.354,.753),.049,ink)
        stick(s,q,(-.056,.127,.32),(.663,.129,.32),.073,'E5AB55')
        for xx in [-.056,.635]:
            s.ball(q,xx,.109,.81,.131,.132,.088,ink,.074)
            s.ball(q,xx,.109,.902,.059,.06,.017,milk)
    elif who=='kid':
        stick(s,q,(-.725,.138,.71),(-.725,2.536,.71),.041,'76C7C4')
        stick(s,q,(-1.1,2.46,.718),(-.32,2.46,.718),.043,ink)
        stick(s,q,(-.689,.141,.32),(.728,.141,.32),.073,'DD9A41')
        for u in [-.683,.705]:
            s.ball(q,u,.1,.56,.138,.138,.074,ink,.097)
            s.ball(q,u,.1,.65,.064,.064,.024,milk)
