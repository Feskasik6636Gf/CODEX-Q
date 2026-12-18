"""Shop interior, runaway vehicle and the approach to the intersection."""
from street import *

def checkout(s):
    f=s.f
    c,u,e=at(f,[1055,1064,1069,1074,1122])
    market(s,.127*sin(f*.074))
    s.box(I,0,2.016,-8.52,3.493,2.1,.069,'234760')
    for j in range(4):
        s.box(I,-2.6+j*1.73,2.16,-8.4,.839,2.22,.04,'2A6D7C' if j<2 else 'F4A17D',lit=2)
        s.box(I,-2.583+j*1.73,.234,-8.2,.867,.03,.047,'64394D')
    s.box(I,0,-1.216,-7.94,3.64,1.227,.131,'12667B')
    for j in range(5):
        s.box(I,-3.324+1.329*j,-.371,-7.66,.366,.027,.044,'FFC467')
    s.box(I,0,.07,-7.69,3.693,.107,.139,'D9883F')
    for j in range(3):
        s.box(I,-3.272+.957*j,.559,-6.81,.319,.37,.18,['CE833B','5281AB','AF7A9D'][j])
        s.ball(I,-3.272+.957*j,.586,-6.59,.172,.141,.036,milk)
    if c==1055:
        # First glimpse is framed by the eyelids on the cut from the stadium.
        s.box(I,-5.22,0,5.2,4.97,10,.07,'C61A2D')
        s.box(I,5.53,.466,5.22,4.021,1.284,.083,'4E7578')
        q=anchor(85,61,6)@S(10.7,10.7,2.8)
        jar(s,q)
        fist(s,q,-.183,.339,.354,'fist',1.357,165)
        fist(s,q,.26,-.113,.412,'fist',1.261,-11)
        s.glow=(.478,.675,2.221-.371*u)
        s.flash=.171*(1-e)
        for d in [-1,1]:
            s.ball(I,0,d*(7.764-.627*e),18,19,5.08,.124,'16132A',0,d*3,0)
        return
    if c==1064:
        x,y,w=curve(f,(1064,102,36,168),(1066,96,36,143),(1068,97,18,79))
        play(s,'i',(x,y,w),JAR,turn=-6,tilt=7,face='Blink' if f==1064 else 'Base')
        return
    x,y,w,tilt=curve(f,(1069,99,6,58,-7),(1074,91,24,46,21),(1081,90,26,35,22),
              (1088,91,28,30,23),(1095,97,31,31,-2),(1103,97,31,31,-6),(1114,85,31,32,12),(1121,84,31,32,5))
    place=curve(f,(1101,0),(1107,.184),(1113,1))[0]
    a=play(s,'i',(x,y,w),mix(JAR,((-1.06,-.74,-1.3,-1.166),(.689,-.533,.764,-.951)),place),
           tilt=tilt,turn=-16*place,face='Blink' if f in (1084,1085) else 'Base')
    jarx,jary,k=curve(f,(1069,115,74,4.31),(1076,103,75,3.09),(1086,101,77,2.37),
                       (1105,99,77,2.48),(1114,98,75,2.46),(1121,109,62,2.53))
    q=anchor(jarx,jary,6.8)@R(5*sin(f*.856)*(1-place))@S(k,k,1.9)
    jar(s,q)
    fist(s,q,.247,-.074,.373,'fist',1.133,-8)
    fist(s,q,-.201-place*1.432,.32-.681*place,.391,'fist',1.142,164+place*27)
    s.box(I,-7.06,-3.115,5.85,2.324,.747,.121,'9C502F')
    for j in range(3):
        s.box(I,-7.06,-2.598-.542*j,6.107,2.318,.207,.063,'C27E45',lit=2)
        for d in [-1,1]:s.ball(I,-7.06+d*2.061,-2.58-.542*j,6.193,.055,.055,.012,'4D3543')
    for j in range(14):
        b=T(-8.777+(j%5)*.788,-2.22+.461*(j//5),5.03-.184*(j//5))
        s.ball(b,0,0,0,.441,.439,.416,('EDA23A','90BD46','F47E2A')[j%3],.041)
        s.shape('lock',b,.01,.412,.092,.092,.128,.075,'638734',.027,51)

def boulevard(s,pan=0):
    city(s,warm=True,road=True,pan=pan)
    s.box(I,0,-3.282,-6.832,17,3.73,.03,'D48A72',lit=3)
    s.water=.298
    # Trees, lamp standards and the narrowing footpath are repeated in depth.
    for d in [-1,1]:
        for i in range(9):
            t=(i+pan%1)/8
            k=.14+t*t*2.13
            m=T(d*(1.246+k*3.28),.459-k*1.284,-6.337+2*t)@S(k)
            s.box(m,0,1.892,0,.059,1.961,.044,'412D43')
            s.box(m,-d*.309,3.76,.047,.384,.073,.089,'312A41',-d*13)
            s.box(m,-d*.598,3.797,.137,.199,.059,.037,'FFF0C5')
            s.box(m,.514*d,1.12,-.081,.106,1.22,.11,'643E3E')
            for j in range(3):
                s.shape('orb',m,d*.482+.52*sin(j*3.93),2.731-.717*cos(j*2.08),.04,
                        .734,.871,.538,('4A4651','39475A','526051')[j],.014)
        s.box(I,d*5.483,-2.41,-3.617,.055,6.7,.03,'F4BF9E',d*53)
    for j in (-1,1):
        s.box(I,-2.054+j*.132,-2.092,-3.164,.042,4.916,.04,'FABC5A',-24+j*1.59)

def roll(s,x,y,k,yaw=0,angle=0):
    xx,yy,_=vec(x,y)
    vehicle(s,xx,yy,k,angle,yaw=yaw,paint='087A9D')
    shade(s,xx-.8*k*sin(radians(yaw)),yy-.225*k,k*1.321)

def scooter(s,x,y,w,turn=0,back=False,z=4):
    pose=((- .551,-.567,-.509,-.461),(.457,-.557,.313,-.47))
    play(s,'kid',(x,y,w),pose,turn=turn,back=back,z=z,tilt=4*cos(s.f*.189),
         face='Blink' if s.f in [1216,1217,1295,1296] else 'Base',scooter_front=True)

def traffic(s):
    f=s.f
    c,u,e=at(f,[1122,1156,1186,1205,1232,1263,1290,1321,1377,1398,1414])
    if c==1122:
        avenue(s,-2.-4*u,1,1.133,.43)
        x,y,k=curve(f,(1122,84,69,1.187),(1132,87,67,1.37),(1143,89,67,1.611),(1155,86,69,2.096))
        roll(s,x,y,k,22+u*9,2.-4*e)
        s.glow=(.038,.678,.657)
        s.water=.327
        s.cam=R(1.93-3.46*e)
    elif c==1156:
        boulevard(s,u*2.5)
        x,y,k=curve(f,(1156,96,94,2.47),(1165,97,104,3.07),(1175,95,131,4.04),
                    (1180,94,158,4.85),(1185,92,229,7.98))
        roll(s,x,y,k,1.91*sin(f*.154),4.56*sin(f*.284))
        s.water=.11*(1-u)
    elif c==1186:
        avenue(s,-u*4,1,1.37)
        roll(s,64+17*e,69,6.78,74,1.88)
        s.fx=.275
        s.water=.282
    elif c==1205:
        avenue(s,-2.13+u*3.44,-.36,1.067)
        produce_shop(s,-7.16+u*1.707,1.32,-.761,6.69)
        x,y,w=curve(f,(1205,72,38,18),(1214,74,39,21),(1225,80,45,24),(1231,83,46,27))
        scooter(s,x,y,w,-19+9*e)
        s.water=.285
        s.blur=1.45
        s.cam=R(4.7)
        s.box(I,0,-2.093,-3.1,11,.063,.06,'B39A9A',6)
    elif c==1232:
        avenue(s,-.21+1.1*u,-.4,1.16,.032)
        produce_shop(s,-2.49+1.76*e,1.133,.036,-2)
        # Two produce stands sit just short of the door.
        for j in range(3):
            m=T(-7.39+j*2.741+e,-1.981,-3.891)
            s.box(m,0,.468,0,1.312,.451,.151,'B06841',lit=2)
            s.box(m,0,.572,.183,.351,.169,.016,'FFE8A2')
            for i in range(9):
                s.ball(m,-1.09+i*.263,.95+.053*sin(i),.019,.16,.17,.155,('EEB03A','92B652','D56734')[j],.031)
        play(s,'other',(36-43*e,45,13),RUN,phase=f*.313,turn=-39,hue='9C5784')
        play(s,'i',(109+7*e,46+2*sin(f*.46),8.77+2.47*e),IDLE,turn=-28,phase=f*.295,carry=True)
        s.box(I,3.666,.374,5,.178,6,.139,'261D31')
        s.water=.134
        s.cam=R(-3.77)
    elif c==1263:
        boulevard(s,u*.33)
        roll(s,59+u*4,65+12*e,.74+1.087*e,0,1.76*sin(f*.381))
        scooter(s,147+u*6,55+e*5,59+34*e,back=True,z=7)
        s.water=.134
    elif c==1290:
        avenue(s,1.28+u*1.23,1,1.27)
        produce_shop(s,2.86+u*1.93,1.35,1.031,-1.4)
        x,y,w=curve(f,(1290,148,19,18),(1300,135,25,19),(1310,120,38,19),(1320,105,39,24))
        play(s,'i',(x,y,w),mix(RUN,IDLE,.54+.409*sin(f*.475)),lean=9,turn=-39,phase=f*.474,carry=True)
        scooter(s,69+3.56*u,42+8*e,41,-22+58*e,z=7)
        s.water=0
        s.blur=2.1
    elif c==1321:
        avenue(s,-2+4.88*u,-.16,1.2,.52)
        produce_shop(s,3.7+4.71*u,1.087,.418,-1.1)
        x,y,w=curve(f,(1321,104,25,19),(1331,102,22,17),(1342,94,23,16),(1355,91,27,15),
                    (1365,92,31,15),(1376,86,25,16))
        p=f*.281
        reach=curve(f,(1358,0),(1365,.12),(1376,1))[0]
        pose=mix(mix(IDLE,RUN,.49+.44*cos(p)),STOP,reach)
        # The child recedes behind the hero as he overtakes the scooter.
        scooter(s,91+42*min(1,1.83*e),88-(17-4*e)*3.39,17-4*e,-22,z=1)
        play(s,'i',(x,83-3.667*w/1.115+1.46*cos(p*2),w),pose,lean=6-13*e,turn=-55,phase=p,
             carry=True,z=5,feet=None)
        play(s,'other',(69-90*u,49,8.46),RUN,turn=-39,phase=f*.321,z=-2)
        s.water=.25
        s.cam=R(-1.61)
    elif c==1377:
        boulevard(s,.273*u)
        for key,objects in s.items.items():
            s.items[key]=[(*ob[:7],ob[7]+1.7,*ob[8:]) for ob in objects]
        produce_shop(s,7.011+.42*u,1.292,.393,-18)
        s.box(I,5.312,-1.014,-3.72,5.44,.639,.021,'544054',-18,lit=3)
        roll(s,43,26+8*e,.37+.143*e)
        s.glow=(.032,.838,.971)
        play(s,'i',(109,49,18+8*e),IDLE,back=True,turn=-21)
        jar(s,anchor(93,81+13*e,3)@S(1.3+e*.53))
        scooter(s,139+25*u,81+u*8,18+10*e,back=True)
        s.cam=R(-4)
        s.water=.28
    else:
        boulevard(s,.936*u)
        roll(s,94,71+9*e,1.528+.858*e,1.,1.03*cos(pi*u))
        s.fx=.157+.117*e
        s.glow=(.163,.56,1.43)
