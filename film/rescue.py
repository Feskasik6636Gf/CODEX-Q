"""Second movement. Shop, approaching truck, raised palm, intervention and handoff."""
from action import *

def glass(s,x,y,k,shake=0):
    q=T(x,y,6)@R(shake)@S(k,k,min(k,2.1))
    jar(s,q)
    fist(s,q,-.236,.314,.322,'fist',1.236,165)
    fist(s,q,.232,-.086,.363,'fist',1.31,-7)

def child(s,x,k,turn=0,face='Base',back=False,z=1,y=-2.76):
    grip=((-1.,-.3,-.91,-.28),(.22,-.37,-.438,-.28))
    actor(s,'kid',x,y,k,grip,turn=turn,tilt=4*sin(s.f*.23),face=face,back=back,z=z)

def elder_hand(s,tip_x,tip_y,angle=0,k=3.5,z=12):
    q=T(tip_x,tip_y,z)@R(angle)@S(k,k,2)
    stick(s,q,(.51,-.02,0),(1.642,-.573,-.184),.189,'F1E4B7',.022)
    stick(s,q,(.578,-.052,.08),(.664,-.114,.04),.158,'287B6D',.016)
    fist(s,q,.454,.012,.16,'point',1.04,0)

def rescue(s):
    f=s.f
    c,u,e=at(f,[1056,1060,1066,1074,1122,1156,1186,1205,1232,1263,1290,1321,1377,1398,
        1414,1456,1467,1499,1524,1538,1585,1599,1620,1641,1687,1730,1754,1795,1800])
    s.cam=T(.072*sin(f*.073),.051*cos(f*.109),0)@R(.36*sin(f*.062))
    if c<1122:
        market(s,.37*sin(f*.074))
        s.blur=.65
        if c==1074:
            s.box(I,-5.77,-3.11,5.85,2.623,.744,.12,'AD5B32')
            for line in range(3):
                s.box(I,-5.77,-2.56-.533*line,6.1,2.624,.188,.062,'E5A361')
            for j in range(15):
                s.ball(I,-7.445+(j%5)*.828,-2.22+.41*(j//5),5.07-.178*(j//5),
                       .431,.439,.41,('F3AF39','86B43E','EF8F2F')[j%3],.022)
        if c<1066:
            actor(s,'i',-2.,-15.81,7.7,JAR,lean=-7)
            glass(s,-.788,.008,6.16+u*.936,3*sin(u*3.14))
            s.flash=.52*(1-u) if c==1056 else .05
            s.glow=(.418,.818,1.29-u*.61)
            if c==1060:
                for d in (-1,1):
                    s.box(I,0,d*(4.128-2.314*pulse(u)),15,12,1.568,.127,'16132A',7*d)
        elif c==1066:
            actor(s,'i',.162,-20.86+3.61*e,5.73-e,JAR,turn=-7,tilt=-12+14*u,
                  face='Blink' if u<.24 else 'Base')
        else:
            k=2.26-.504*min(1,e*2.95)
            x=-.985+.684*e
            y=-2.44-k*1.703
            let_go=max(0,min(1,(u-.68)*4))
            actor(s,'i',x,y,k,mix(JAR,((-1.,-.34,-1.37,-1.2),(.64,-.51,.11,-.81)),let_go),
                  tilt=11*sin(e*6.24),turn=-5-23*let_go,face='Angry' if e<.42 else 'Base')
            if let_go<.39:
                glass(s,x+.086,-2.478+.527*k,k*1.167,9*sin(u*29))
            else:
                jar(s,T(x+.534,-1.926,6)@S(1.241))
                fist(s,I,x+.736,-1.98,6.59,size=1.456)
                fist(s,I,x-1.394,-2.321,6.531,size=1.17)
            s.glow=(.438,.858,.185)
    elif c in (1122,1156,1186):
        road=c==1156
        city(s,pan=6.-10.34*e,shop=not road,warm=True,road=road)
        s.water=.224
        if c==1122:
            k=.956+1.023*e
            vehicle(s,-2.019+3.43*e,-2.39+.075*e,k,2-4*u,yaw=41-18*e)
            s.cam=R(1.8-2.5*u)
            s.ball(I,-1.58+2.7*e,-2.743,-2.7,3.55*k,.24,.09,'463B59',lit=0)
        elif c==1156:
            k=1.863+3.209*e
            y=-2.431-5.14*e
            vehicle(s,.763-.969*e,y,k,5*sin(f*.31),yaw=1.3*sin(f*.4))
            s.cam=R(3*sin(f*.52))
        else:
            vehicle(s,-1.869+9.174*e,-1.338,4.686,1.,yaw=62)
            s.fx=.6
            trails(s,-2,.65,1.4,0,'FAD4AB')
    elif c==1205:
        city(s,2.93+3.41*u,True,True)
        s.blur=2.76
        child(s,-1.24-.89*e,1.294+.361*u,turn=-21,face='Blink' if .61<u<.75 else 'Base')
        s.water=.193
        shade(s,-1.24-.89*e,-2.714,1.2)
    elif c==1232:
        city(s,-.68+u,True,True)
        s.water=.19
        actor(s,'other',-.98-5.52*u,-2.573,.973,RUN,turn=-44,phase=f*.29,hue='A45283')
        actor(s,'i',2.68-1.84*e,-1.942-.374*e,.735,IDLE,turn=-27,phase=f*.289,carry=True)
        s.cam=R(1.6-u*2.8)
    elif c==1263:
        city(s,warm=True,road=True)
        vehicle(s,-2.711+1.06*u,-1.83-.68*e,.765+1.06*e,1.372*sin(f*.344),yaw=-2)
        child(s,3.49,3.27+1.694*e,back=True,z=7,y=-13.036-5.79*e)
        s.water=.0
    elif c==1290:
        city(s,pan=2.61*u,shop=True,warm=True)
        s.blur=2.56
        actor(s,'i',5.697-3.826*e,-2.049,1.103,IDLE,lean=12,turn=-39,phase=f*.41,carry=True)
        child(s,-2.78+.79*e,2.58,turn=-38+38*e,face='Surprise',z=6,y=-9.21)
        s.water=0
    elif c==1321:
        city(s,pan=-2.76+4.366*u,shop=True,warm=True)
        s.water=.174
        k=1.237+.218*(1-e)
        x=1.08-4.17*e
        shade(s,x,-2.831,1.25)
        shade(s,-.82+3.813*e,-2.763,.944)
        child(s,-.82+3.813*e,1.007,turn=-21,z=2)
        actor(s,'i',x,-2.854,k,((-.877,-.492,-1.138,-.255),(.491,-.62,.531,-.877)),
              lean=10-14*e,turn=-49,phase=f*.204,carry=True,z=6)
        actor(s,'other',-3.14-6.69*e,-1.947,.774,RUN,turn=-44,phase=f*.251,hue='985377',z=-2)
    elif c==1377:
        city(s,road=True,warm=True)
        s.cam=R(6-4*u)
        vehicle(s,-1.81,-1.622,.543+.584*e,yaw=3)
        actor(s,'i',2.359,-4.012,1.21,IDLE,back=True,turn=-19,carry=True)
        child(s,5.931,1.132,back=True,y=-5.349)
    elif c==1398:
        city(s,road=True,warm=True)
        vehicle(s,.455-e,-2.311,1.496+1.364*e,-5*sin(u*pi),yaw=-5)
        s.fx=.43+u*.31
    elif c==1414:
        city(s,pan=1.212+1.04*e,shop=True,warm=True)
        s.water=0
        s.blur=2.
        child(s,4.227,1.01,turn=-28,face='Surprise')
        k=1.936+1.542*e
        x=-.796+.44*u
        y=-k*3.022
        arm=((-1.,.348,-1.415,.909),(.683,-.43,.568,-.946))
        pose=mix(STOP,arm,e)
        actor(s,'i',x,y,k,pose,lean=-8+12*e,turn=-12,tilt=-15*e,
              face='Angry' if e<.63 else 'Blink',gesture='open')
        jar(s,T(x+.614*k,y+1.903*k,4.08)@S(k,k,1.))
        fist(s,I,x+.611*k,y+1.84*k,4.812,size=k)
    elif c==1456:
        city(s,shop=True,warm=True)
        s.blur=3.
        s.water=0.
        q=T(-3.414+.3*u,.56,4)@R(7-17*e)@S(5.67,5.67,2)
        stick(s,q,(-.013,.0,0),(2.,-.385,0),.185,violet)
        s.shape('limb',q,.085,-.036,.017,.164,.16,.154,'4F34A6',.095,-77)
        fist(s,q,.018,.164,.06,'open',1.53,16*e)
    elif c==1467:
        city(s,pan=2.17-2.893*u,shop=True,warm=True)
        s.blur=2.5
        s.water=0
        if u<.30:
            actor(s,'sage',6.178,-16.84,5.327,IDLE,turn=-18,tilt=-4.,face='Talk')
            elder_hand(s,-.475,1.152+1.67*e,-74+16*e,5.839)
        else:
            actor(s,'sage',-.74,-1.48,4.51,IDLE,turn=-14,phase=pi*(u-.42)*3+.5)
            actor(s,'i',6.607,-1.221,4.024,turn=-26,step=.41)
            s.water=.257
    elif c in (1499,1524,1538,1585):
        city(s,pan=.71+e,shop=True,warm=True)
        s.blur=1.42
        if c==1499:
            vehicle(s,-4.816+e,-2.411,1.66+1.14*e,-2+2*e,yaw=-12)
            elder_hand(s,3.34-2.985*e,.145+.327*u,-57+57*e,4.734)
        elif c==1524:
            s.water=0
            actor(s,'sage',7.151,-15.993,5.22,turn=-11,tilt=-4)
            elder_hand(s,-6.53+.33*e,-.86+.428*e,0,7.169)
        elif c==1538:
            s.water=0
            k=11.12-2.12*e
            x=-1.91+1.038*e
            vehicle(s,x,.395-.95*k,k,0,yaw=1.67)
            elder_hand(s,x+.084,.284-.14*pulse(u),-9+1.31*sin(u*6.2),6.031,z=16)
            if u<.16:
                s.glow=(.395,.54,1.22*(1-u/.16))
                dust(s,-1.689,.439,.03+u*4.6,19,.96,True,19)
                shake(s,.74*(1-u/.16))
            if u>.69:
                actor(s,'sage',9.68-(u-.69)*10.65,-11.708,3.526,turn=-18,z=11)
        else:
            vehicle(s,-6.925,-2.35,3.346-1.286*e,0,yaw=9)
            actor(s,'sage',-.99,-3.19,1.657-.349*e,STOP,turn=-35,gesture='point',z=6)
            actor(s,'i',3.877,-3.19,1.729-.405*e,IDLE,turn=-14,carry=True,z=5)
            child(s,6.622,.886,turn=-21,z=4)
            s.water=.145
    elif c in (1599,1620,1641):
        city(s,pan=1.27+1.844*u,shop=True,warm=True)
        s.blur=2.234
        s.water=.0
        if c==1599:
            vehicle(s,-7.309,-1.974,2.674)
            child(s,5.27,1.932,turn=-17,y=-6.614)
            actor(s,'i',-.235+.53*e,-5.941,2.216,((-.632,-.417,-.698,-1.157),(.844,.551,1.676,.969-.158*e)),
                  turn=29+12*u,lean=-13,carry=True,z=5)
        elif c==1620:
            vehicle(s,-8.34,-3.66,2.614)
            actor(s,'i',2.72,-6.91,2.29,IDLE,turn=-19,tilt=12*e,carry=True)
            actor(s,'sage',-2.08,-6.901,2.298,
                  ((-.61,-.524,-.512,-.924),(.997,.613,1.562,1.622-.16*e)),
                  turn=21,lean=-8,face='Talk',z=6)
        else:
            vehicle(s,-9.121,-6.26,4.51)
            actor(s,'i',6.404,-10.936,3.138,turn=-13,tilt=4*sin(f*.154),face='Blink' if f in [1668,1669] else 'Base')
            actor(s,'sage',-2.4+.44*u,-13.278,3.543,IDLE,turn=12,tilt=4*sin(f*.257),
                  face='Talk' if sin(u*25)>-.2 else 'Base',z=3.)
            words=['YO'] if f<1646 else (['YOU'] if f<1650 else ["YOU DIDN'T"])
            if f>=1665:words.append('RUN.')
            sign(s,1.062,2.661,words,3.058,1.391)
    elif c in (1687,1730):
        city(s,shop=True,warm=True)
        s.blur=2.421
        s.water=0.
        if c==1687:
            actor(s,'i',3.376,-13.181,5.64,IDLE,turn=-14)
            actor(s,'sage',-5.693,-15.915,5.7,IDLE,turn=21,z=4.)
            jar(s,T(2.285,-.95,6.726)@S(5.203,5.203,2.2))
            reach=min(1,e*2.86)
            q=T(-3.4+5.6*reach,-2.87+4.326*reach,11)@R(-27+19*e)@S(4.517,4.517,2)
            stick(s,q,(-1.618,-.954,0),(-.295,-.126,.03),.192,'EBDDB4')
            stick(s,q,(-.428,-.204,.04),(-.292,-.114,.049),.169,'218272')
            fist(s,q,0,0,.178,'point',1.44,177)
        else:
            actor(s,'i',1.828,-6.155,2.312,IDLE,turn=-27,tilt=8*e,carry=True)
            actor(s,'sage',-2.431,-5.746,2.08,
                  ((-.786,-.462,-.778,-.941),(.87,-.428,1.758-.684*e,-.21-.426*e)),
                  lean=-8+16*e,turn=26,face='Talk',z=5)
    else:
        city(s,pan=.77+u*.61,shop=True,warm=True)
        if c==1754:
            vehicle(s,-7.19,-.86,3.54)
            actor(s,'i',6.831,-1.843,3.827,step=.53,turn=-31)
            actor(s,'sage',-1.08-.821*u,-1.938,3.88,turn=-12,phase=u*5.12,z=3)
            s.water=.252
        else:
            vehicle(s,-5.914,-2.046,1.53,yaw=53)
            actor(s,'i',1.712,-2.466,1.064,turn=-25,carry=True)
            actor(s,'sage',.286-.71*u,-2.56,.913,phase=1.22*u,turn=-36,z=3)
            child(s,5.14,.806,turn=-23)
