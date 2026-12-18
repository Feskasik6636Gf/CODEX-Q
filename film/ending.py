"""Intervention. The bumper, hands and jar lid use shared contact points."""
from traffic import *
from rescue import elder_hand

def pickles(s,centre,w,hand=True,lid=None,tilt=0,depth=8):
    k=w/7.2
    q=anchor(*centre,depth)@R(tilt)@S(k,k,min(2,k))
    s.shape('drum',q,0,0,0,.284,.373,.271,'89A751',.059)
    s.shape('drum',q,0,.34,0,.247,.052,.239,'BACB96',.075)
    s.shape('drum',q,0,.394,0,.212,.013,.203,'30492D',.05)
    s.shape('drum',q,0,-.036,0,.292,.148,.286,'F2E7AD',.029)
    s.text(q,'PICKLES',0,-.027,.304,.223,.061,'273621')
    for d in (-1,1):
        s.box(q,d*.168,-.254,.218,.021,.047,.016,'B3C375')
    s.box(q,-.166,.187,.261,.028,.063,.016,'B7D476')
    if hand:
        fist(s,q,-.288,.02,.19,size=1.214,a=173)
    x,y=centre
    if lid is None:lid=(x,y-.428*k*12,0,0)
    x,y,a,t=lid
    m=anchor(x,y,depth+.35)@R(a)@S(k,k,min(2,k))
    s.shape('drum',m,0,0,0,.303,.069,.294,'E4A63E',.071)
    for i in range(10):
        theta=i*.314+t
        s.box(m,.284*cos(theta),0,.309,.009,.04,.009,'A6602A')
    s.box(m,0,.054,.305,.264,.006,.013,'FFCF60')

def shoes(s,f):
    arrival=f<1499
    c,u,e=at(f,[1467,1499] if arrival else [1754,1795])
    avenue(s,.615-1.81*e,0,1.097)
    s.water=.263
    s.blur=2.132
    if arrival:
        # Delay the second contact and roll from toe to sole.
        a,b,ha,hb,x,y=curve(f,(1467,79,88,17,1,62,-1),(1472,91,80,0,14,55,-16),
            (1479,82,112,0,26,64,-27),(1485,78,126,0,6,79,-23),(1490,76,122,0,0,81,-26),
            (1498,73,122,0,0,87,-26))
        other=184-5*e
    else:
        roll(s,-61,46,4.168,23,-7)
        a,b,ha,hb,x,y=curve(f,(1754,67,102,0,0,77,-6),(1762,72,102,1,0,83,-7),
            (1766,90,103,21,0,92,-7),(1770,82,90,33,0,86,0),(1775,80,96,0,27,85,1),
            (1780,65,96,0,14,92,2),(1788,54,129,0,0,97,5),(1794,43,127,1,0,88,3))
        other=180-64*e
    for j,(xx,h) in enumerate([(a,ha),(b,hb)]):
        ankle=vec(xx,78-h,3-j)
        knee=vec((x+xx)*.5+14+7*j,32-.657*h,3-j)
        hip=vec(x+18*j-7,y+2,3-j)
        stick(s,I,hip,knee,.647,'332E41',.08)
        stick(s,I,knee,ankle,.638,'2C2539',.079)
        boot=T(*ankle)@R(-.66*h)@Y(17)@S(1.12,.936,1.)
        s.shape('sweater',boot,0,.106,.25,1.019,.771,.646,'0A7067',.079)
        s.shape('sweater',boot,.036,-.424,.285,1.062,.317,.671,'C39459',.063)
        s.box(boot,.02,-.256,.987,.907,.049,.024,'F0C76F')
        for d in [-1,1]:s.box(boot,d*.497,.197,.88,.028,.364,.031,'EFB666',d*11)
    s.shape('sweater',anchor(x,y,4),0,1.29,0,2.824,2.764,.71,'E8DBB0',.043)
    s.box(anchor(x,y,5),0,-1.,0,2.356,.068,.139,'4B9781')
    for j in range(1 if arrival else 2):
        px=other+26*j
        n=vec(px,74,1)
        knee=vec(px-17,24,1)
        stick(s,I,n,knee,.621,'2C263C',.062)
        stick(s,I,knee,vec(px+3,-15,1),.629,'2C263C',.072)
        s.mesh('sneaker',T(*n)@S(4.51,4.51,2)@Y(-72),'FFFFFF',-1)

def dent(s,x,y,k,buckle):
    m=anchor(x,y,-1.4)@S(k,k,1.)
    s.box(m,-.678,0,0,1.803,1.051,.16,'07799C')
    s.box(m,-.653,.461,.21,1.699,.072,.061,'FFF2BC',-9)
    s.box(m,0,-.034,.38,.713,.384,.034,'26213A',-5)
    s.box(m,-.849,-.113,.55,.129,.161,.014,'FFF1D1')
    # Compress the bars at the finger, leaving the outside edges on their mounts.
    for j in range(4):
        for d in (-1,1):
            p=(0.,.224-j*.17,.45)
            for i in range(1,6):
                t=.121*i*d
                r=(t,.224-j*.17-.106*t-.142*buckle*(1.-np.exp(-9*t*t)),.45)
                stick(s,m,p,r,.016,'506289',0)
                p=r
    s.shape('block',m,-.046,-.027,.62,.126,.126,.055,'FFF1C2',.031)
    s.shape('block',m,-.026,-.027,.713,.068,.071,.042,'148899',.06)

def stop(s):
    f=s.f
    c,u,e=at(f,[1414,1449,1456,1467,1499,1524,1538,1565,1585,1599])
    if c==1467:
        shoes(s,f)
        return
    avenue(s,-.169+1.52*u,-.51 if c<1499 else .667,1.35)
    s.water=0
    s.blur=2.114
    if c==1414:
        x,y,w,arm,rolloff=curve(f,(1414,96,37,29,0,0),(1420,97,42,31,.1,0),
            (1425,95,46,32,.46,8),(1432,99,57,36,1,24),(1440,98,60,39,.77,12),
            (1448,104,61,43,.74,8))
        scooter(s,146+32*e,66+7*e,18+5*e,-17,z=1)
        pose=mix(((-1.,-.08,-1.573,.004),(.73,-.44,.853,-.98)),
                 ((-1.052,.318,-1.593,.697),(.623,-.539,.726,-1.07)),arm)
        m=play(s,'i',(x,y,w),pose,lean=-9+7*arm,turn=-18,tilt=rolloff,
               face='Angry' if f<1426 else 'Blink',gesture='open',z=5)
        wx,wy=(m@T(*pose[1][2:])@T(0,1))[:2,3]
        pickles(s,((wx+8)*12+5,(4.5-wy)*12+1),15+4*e)
        if f>=1427:
            shake(s,.91*pulse((f-1427)/22))
            s.ball(anchor(x,y+10,8),0,0,0,.308,.061,.044,milk,0,6,0)
    elif c==1449:
        x,y,w=curve(f,(1449,131,43,62),(1452,198,42,86),(1455,301,39,105))
        play(s,'i',(x,y,w),IDLE,turn=-13,face='Blink')
        m=anchor(62+12*e,56-5*e,8)
        stick(s,m,(.03,-.231,0),(4.36,-1.435,0),1.155,'B40E2B',.145)
        stick(s,m,(4.36,-1.435,0),(10,-.77,0),1.346,'BB0F30',.126)
        fist(s,m,.18,.06,1,'open',8.66,13-14*e)
    elif c==1456:
        play(s,'sage',(172-3*u,29,87),turn=-15,tilt=-6)
        elder_hand(s,-.711-.416*u,1.659+.407*e,-73+5*e,6.939)
    elif c==1499:
        roll(s,34-28*e,70+30*e,2.724+1.84*e,6,2)
        x,y,a=curve(f,(1499,153,63,-66),(1507,151,57,-52),(1515,130,52,-9),(1523,111,48,-1))
        elder_hand(s,*vec(x,y)[:2],a,4.515+2*e)
        s.water=.139*(1-e)
    elif c==1524:
        play(s,'sage',(193,26,75),turn=-10,tilt=-7)
        roll(s,-182+148*e,170,10.203,0,0)
        elder_hand(s,*vec(84+3*e,54)[:2],-6,6.937)
    elif c==1538:
        x,y,k=curve(f,(1538,93,49,12.5),(1542,85,48,12.1),(1555,85,51,11.309),(1564,78,52,8.75))
        dent(s,x,y,k,1-(1-u)**8)
        elder_hand(s,*vec(x,y+2)[:2],-2+1.5*sin(f*.731),7.202-1.533*e)
        if f<1544:
            dust(s,-.574,.049,.081+u*2.122,23,.847,True,16)
            s.glow=(.454,.54,1.417*(1-u*5))
            shake(s,1-u*4)
        if f>1559:play(s,'sage',(241-(f-1560)*7,34,68),turn=-16,z=7)
    else:
        tx,ty,k,x,y,w,hx,hy,hw=curve(f,(1565,77,50,8.49,185,32,63,266,9,58),
            (1570,64,44,6.7,141,34,52,232,13,56),(1575,57,41,5.421,109,32,41,214,11,48),
            (1580,55,40,4.63,101,32,36,191,11,46),(1585,54,42,3.28,95,39,30,157,18,34),
            (1591,50,39,3.01,80,39,21,126,25,25),(1598,57,38,2.869,81,37,16,109,26,18))
        roll(s,tx-1.125*k*12,ty+.993*k*12,k,31,0)
        m=play(s,'sage',(x,y,w),IDLE,turn=-18,tilt=-4,z=5)
        a=m@T(-.39,.986,.139)
        fingertip=vec(tx,ty,9)
        cuff=vec(tx+w*.46,ty+w*.061,9)
        stick(s,I,(*a[:2,3],7),cuff,w/77.,'F2E3B6',.039)
        fist(s,I,fingertip[0]+w*.033,fingertip[1]-.027,10,'point',w/13.5,2)
        play(s,'i',(hx,hy,hw),IDLE,turn=-21,carry=True,z=3,phase=.379*f)
        if f>=1590:scooter(s,224-6*(f-1590),54,11,-31)
        s.water=.141*e if c==1585 else 0.
