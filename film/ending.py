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
    s.box(m,0,-.034,.38,.713,.384,.034,'13142E',-5)
    s.box(m,-.849,-.113,.55,.129,.161,.014,'FFF1D1')
    # Compress the bars at the finger, leaving the outside edges on their mounts.
    for j in range(4):
        for d in (-1,1):
            p=(0.,.224-j*.17,.45)
            for i in range(1,6):
                t=.121*i*d
                r=(t,.224-j*.17-.106*t-.142*buckle*(1.-np.exp(-9*t*t)),.45)
                stick(s,m,p,r,.019,'435A84',0)
                p=r
    s.shape('block',m,-.046,-.027,.62,.126,.126,.055,'FFF1C2',.031,shade=0)
    s.shape('block',m,-.026,-.027,.713,.068,.071,.042,'148899',.06,shade=0)

def stop(s):
    f=s.f
    c,u,e=at(f,[1414,1449,1456,1467,1499,1524,1538,1565,1585,1599])
    if c==1467:
        shoes(s,f)
        return
    avenue(s,-.169+1.52*u,-.51 if c<1499 else .667,1.35)
    s.water=0
    s.blur=2.114
    if c in (1414,1449,1456,1599):produce_shop(s,-1.763+.39*e,1.285,-.13,-4)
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
        roll(s,-194+178*e,173,10.203,0,-4)
        elder_hand(s,*vec(84+3*e,54)[:2],-6,6.937)
    elif c==1538:
        x,y,k=curve(f,(1538,93,49,12.5),(1542,85,48,12.1),(1555,85,51,11.309),(1564,78,52,8.75))
        dent(s,x,y,k,1-(1-u)**8)
        elder_hand(s,*vec(x+2,y+5)[:2],-1+1.5*sin(f*.731),8.328-1.533*e)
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
        # Keep the grille emblem on the fingertip through the reverse dolly.
        yaw=41
        grille=Y(yaw)@T(0,.948,2.074)
        roll(s,tx-grille[0,3]*k*12,ty+grille[1,3]*k*12,k,yaw,0)
        if f<1586:
            # Raking angle of the four bars, seen at the bent corner of the cab.
            panel=anchor(tx,ty,3.992)@S(k,k,.521)@Y(yaw)
            s.box(panel,0,-.101,.04,.661,.39,.071,'17182C')
            for jj in range(4):
                s.box(panel,0,.145-.159*jj,.144,.625,.019,.038,'466286',5-jj*3)
            s.shape('block',panel,-.036,0,.221,.119,.101,.035,'FFF1BC',.022,shade=0)
            s.box(panel,-.031,0,.263,.052,.065,.021,'057997')
        m=play(s,'sage',(x,y,w),IDLE,turn=-18,tilt=-4,z=5,hidden_arm=0)
        a=m@T(-.39,.986,.139)
        fingertip=vec(tx,ty,9)
        cuff=vec(tx+w*.46,ty+w*.061,9)
        stick(s,I,(*a[:2,3],7),cuff,w/77.,'F2E3B6',.039)
        fist(s,I,fingertip[0]+w*.036,fingertip[1]-.069,10,'point',w/13.5,2)
        play(s,'i',(hx,hy,hw),IDLE,turn=-21,carry=True,z=3,phase=.379*f)
        if f>=1590:scooter(s,224-6*(f-1590),54,11,-31)
        s.water=.141*e if c==1585 else 0.


def pat(s,who,pos,contact,elbow,turn,lean,tilt,carry=False):
    # Convert screen-space elbow and contact points into the shoulder frame.
    k=pos[2]/(13.38 if who=='i' else 13.02)
    def local(p):
        a=R(-lean)@np.array([(p[0]-pos[0])/(12*k),(pos[1]-p[1])/(12*k),0,1])
        return (a[0],a[1]+.864)
    pose=(IDLE[0],(*local(elbow),*local(contact)))
    play(s,who,pos,pose,turn=turn,lean=lean,tilt=tilt,z=6,carry=carry)
    # Visible fingertips articulate over the fabric of the hat.
    q=anchor(*contact,8.74)@R(19-24*sin(s.f*.33))@S(k,k,1)
    for j in range(4):
        stick(s,q,(.021,.049-.05*j,0),(.297-j*.019,.034-.054*j,.04),.037,skin,.009)

def unscrew(s,centre,w,lid,shoulder,size):
    x,y,a,t=lid
    pickles(s,centre,w,lid=lid)
    q=anchor(x-w*.29,y-w*.178,10)@R(a-21)@S(size,size,1.92)
    palm=(q@T(-.023,.048))[:2,3]
    start=vec(*shoulder,9.614)
    end=(palm[0],palm[1],9.794)
    stick(s,I,start,end,.182*size,'E9DCAD',.036)
    stick(s,q,(-.247,-.021,.053),(-.174,.016,.166),.163,'1B726A',.024)
    s.shape('sweater',q,0,0,.27,.164,.137,.117,skin,.098)
    for j in range(4):
        h=.116-j*.057
        a=(.067,h,.298)
        b=(.262-.026*j,h+.022,.378)
        p=(.327-.032*j,h-.037-.052*sin(t),.48)
        stick(s,q,a,b,.037,skin,.006)
        stick(s,q,b,p,.037,skin,.006)
    stick(s,q,(.053,-.043,.438),(.188,-.146,.451),.051,skin,.007)

def goodbye(s):
    f=s.f
    c,u,e=at(f,[1599,1620,1641,1687,1730,1754,1795,1800])
    if c==1754:
        shoes(s,f)
        return
    avenue(s,.992+u*.448,-.12,1.179)
    s.blur=3.06
    s.water=0.
    if c in (1599,1620,1687,1730,1795):produce_shop(s,-2.811+1.14*u,1.477,.084,-.73)
    if c==1599:
        roll(s,-65,104,4.632)
        x,y,hx,hy,ex,ey=curve(f,(1599,85,46,101,75,102,88),(1603,89,48,109,57,104,69),
            (1606,91,47,124,44,109,56),(1611,91,45,128,49,109,54),
            (1616,87,46,127,44,106,58),(1619,86,45,122,49,106,60))
        scooter(s,140,56+3.23*sin(f*.51),28,-17,z=2)
        pat(s,'i',(x,y,34),(hx,hy),(ex,ey),24,-13,-17,True)
    elif c==1620:
        roll(s,-48,97,4.758)
        x,y,w,tilt=curve(f,(1620,144,33,42,-8),(1624,132,38,43,2),
                     (1629,118,48,43,11),(1635,116,49,44,12),(1640,125,42,44,9))
        play(s,'i',(x,y,w),IDLE,turn=-11,tilt=tilt,carry=True,z=1,face='Blink' if 1625<f<1637 else 'Base')
        hx,hy,ex,ey=curve(f,(1620,98,52,84,65),(1624,106,21,89,42),(1628,108,26,87,48),
                    (1633,101,29,82,43),(1636,96,32,80,54),(1640,94,77,77,86))
        pat(s,'sage',(59+e*4,39+3*e,37),(hx,hy),(ex,ey),19,-7,3)
    elif c==1641:
        roll(s,-14,129,8.238)
        play(s,'i',(178-3*u,36,57),turn=-19,tilt=4*sin(f*.161),face='Blink' if f in (1668,1669) else 'Base')
        play(s,'sage',(70-15*e,63+4*sin(f*.184),57),turn=14,tilt=4*sin(f*.257),
             face='Talk' if sin(u*25)>-.2 else 'Base',z=7)
        words=['YO'] if f<1646 else (['YOU'] if f<1650 else ["YOU DIDN'T"])
        if f>=1661:words.append('RUN.')
        sign(s,1.796,2.553,words,2.807,1.247)
    elif c==1687:
        play(s,'i',(155,-32,82),IDLE,turn=-18,z=2,hidden_arm=0)
        play(s,'sage',(21,1,74),IDLE,turn=24,z=3,hidden_arm=1)
        x,y,w=curve(f,(1687,145,82,33),(1696,130,73,34),(1706,120,71,39),
                    (1719,120,71,41),(1725,123,92,43),(1729,123,98,43))
        hx,hy,a,t=curve(f,(1687,67,107,-12,0),(1695,108,65,-17,0),(1699,125,50,0,0),
                   (1704,x,y-w*.696,2,.11),(1712,120,43,-1,1.29),(1718,120,44,0,2.76),
                   (1720,120,42,0,3.7),(1725,110,47,14,4.2),(1729,106,44,17,4.4))
        stick(s,I,vec(149,47,6),vec(x-w*.27,y,7),.767,'B50F30',.085)
        if f<1699:
            pickles(s,(x,y),w)
            # Approach with the palm open before it wraps around the lid.
            m=anchor(hx,hy,11)@R(-18)@S(5.279,5.279,2.)
            stick(s,m,(-1.36,-.875,.1),(-.389,-.08,.13),.218,'F0DFB4',.017)
            fist(s,m,-.223,.021,.291,'open',1.418,-103)
        else:
            unscrew(s,(x,y),w,(hx,hy,a,t),(0,81),5.79)
    elif c==1730:
        roll(s,-65,109,4.654)
        play(s,'i',(119-4*e,26+3*e,39),IDLE,turn=-19,tilt=12-4*e,z=2,hidden_arm=0)
        play(s,'sage',(67,52+4*e,33),IDLE,turn=20,tilt=6,face='Talk' if u<.6 else 'Base',z=3,hidden_arm=1)
        x,y,hx,hy=curve(f,(1730,110,86,102,63),(1736,110,85,101,64),
           (1742,109,81,102,66),(1747,108,79,97,77),(1753,108,77,93,87))
        stick(s,I,vec(102,54,7),vec(x-6,y,7),.514,'B50F30',.042)
        unscrew(s,(x,y),18,(hx,hy,9-12*e,4+u),(54,79),2.857)
    elif c==1795:
        s.blur=1.04
        s.water=.179
        roll(s,4,81,2.57,63)
        play(s,'i',(102,26,15),IDLE,turn=-23,carry=True)
        play(s,'sage',(106+6*e,39,13),IDLE,turn=27,phase=1.2*u,z=5)
        scooter(s,154,43,11,-26)
