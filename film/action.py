"""One-off film blocking. All timing is in the source's zero-based 30 fps clock."""
from places import *
from bisect import bisect_right

def at(f,cuts):
    i=bisect_right(cuts,f)-1
    first=cuts[i]
    u=(f-first)/max(1,cuts[i+1]-first-1)
    return first,u,u*u*(3.-2*u)

def shake(s,a):
    s.cam=T(.081*a*sin(s.f*6.71),.055*a*cos(s.f*2.2),0)@R(.46*a*cos(s.f*4.6))@s.cam
def shade(s,x,y,k):
    s.ball(I,x,y,-3.1,k*.96,k*.129,.011,'313153',0,0,0)
def dust(s,x,y,t,n=36,power=1,bright=False,z=5):
    g=Random(194)
    for j in range(n):
        a=g.random()*6.28
        r=(.4+g.random()*3.5)*max(0.,t)**.75*power
        w=(1-.72*min(1,t))*g.uniform(.047,.37)*power
        color=g.choice(('FFDF7C','FEFADE','FFE4B7') if bright else
                       ('483952','574957','A07266','898DAE','A4A3AF'))
        s.box(I,x+cos(a)*r,y+sin(a)*r-t*t*1.5,z+g.uniform(-1,1),w,w*g.uniform(.3,1.14),.084,
              color,degrees(a)+j*t*95,.73)
def trails(s,x,y,amount=1,angle=0,c='FCEABC'):
    rng=Random(115)
    for j in range(12):
        s.box(T(x,y,4)@R(angle),rng.uniform(-1,1)*amount,rng.uniform(-.39,.39),0,
              rng.uniform(.42,1.79)*amount,.014,.019,c)
def sign(s,x,y,lines,w=3.61,h=1.07):
    m=T(x,y,15)
    s.ball(m,0,0,0,w,h,.14,'1B1126',0,0,0)
    s.ball(m,0,0,.16,w-.064,h-.06,.13,'FFF8EF',0,0,0)
    s.shape('tri',m,w*(.5 if s.f<1641 else -.5),-h,.11,.233,.498,.091,'FFF8EF',0,152 if s.f<1641 else -152,0)
    for j,text in enumerate(lines):
        s.text(m,text,0,.28*(len(lines)-1)-.55*j,.44,min(w*.843,.174*len(text)),.211,'24162E',2)

def pit(s,x,y,k):
    m=T(x,y,-4.52)@S(k,k,1)
    s.ball(m,0,0,0,1.87,.68,.039,'191734',0,0,0)
    for j in range(18):
        a=j*6.283/18
        s.box(m,1.716*cos(a),.609*sin(a),.041,.324,.177,.137,
              ['39334A','464263','353041'][j%3],20*cos(a+1.57),1)
        s.box(m,2.06*cos(a),.893*sin(a),.03,.48,.014,.014,'1E1D37',-degrees(-a))

def lightpole(s,x,y,k,angle):
    m=T(x,y,1.127)@R(angle)@S(k)
    s.box(m,0,3.58,0,.11,3.54,.12,'766E8F',0,1)
    s.box(m,.062,3.51,.08,.036,3.55,.04,'9CA8BD')
    s.box(m,0,6.998,.15,1.14,.592,.17,'232337')
    for i in range(3):
        for j in range(2):
            s.box(m,-.675+i*.691,6.704+.58*j,.37,.284,.21,.086,'FFF8DF')

def fidget(i,f):
    return (f+i*31)%88>4

def stands(s,x,y,k,a=0,close=False,banner=True):
    m=T(x,y,-1.4)@R(a)@S(k,k,.81)
    s.box(m,0,0,0,4.5,.22,.14,'3B3550')
    s.box(m,0,-.181,.23,4.53,.045,.04,'FFAE56')
    if not close and banner:s.text(m,'END ZONE    07',0,-.518,.28,3.39,.264)
    hues=['713991','279A8C','D45F72','E38632','3D78B1','7656BD']
    for i in range(8 if close else 12):
        u=.926 if close else .69
        h=.592*u
        b=m@T((i-(3.5 if close else 5.5))*u,.7*h,.19)@R(4*sin(i+s.f*.21))@S(h)
        col=hues[i%6]
        s.shape('sweater',b,0,0,0,.521,.624,.38,col,.04)
        s.box(b,0,-.45,.343,.42,.026,.035,'3D3457')
        s.ball(b,0,1.122,.01,.512,.477,.414,skin,.042)
        for d in (-1,1):
            s.ball(b,d*.175,1.14,.512,.077,.064 if fidget(i,s.f) else .017,.022,milk)
            s.ball(b,d*.175,1.14,.541,.035,.039,.014,ink)
            stick(s,b,(d*.07,.41,.388),(d*.185,.175,.397),.018,milk,.001)
            stick(s,b,(d*.245,-.541,.139),(d*.38,-1.363+.118*sin(s.f*.312+i+d),.65),.107,skin)
            s.ball(b,d*.38,-1.33+.118*sin(s.f*.312+i+d),.76,.162,.101,.155,milk)
            stick(s,b,(d*.456,.401,.01),(d*.67,.61+.66*sin(s.f*.32+i),.22),.119,col)
        s.box(b,0,1.463,.42,.483,.061,.033,col)
        if i%3==1:s.shape('hat',b,0,1.468,.047,.519,.214,.443,col,.05)
        if i%3==2:stick(s,b,(-.372,.66,.579),(.439,-.511,.579),.062,'33304F',.014)
        if s.f>=805:
            for d in (-1,1):stick(s,b,(0,.86,.515),(d*.134,.934,.487),.032,milk,.003)
        else:s.ball(b,0,.91,.45,.093,.09+.043*sin(i+s.f*.4),.02,milk)

def fight(s):
    f=s.f
    c,u,e=at(f,[0,23,60,77,99,120,134,151,160,181,192,210,232,257,284,311,330,
                 345,352,376,385,397,422,450,456,466,475,488,496,518,540,548,582,600,611,
                 623,638,676,714,725,738,749,779,805,817,840,862,888,896,912,925,932,940,
                 946,962,975,994,1020,1056])
    if c<488 or c>=840:
        pan=(f-c)*(.236 if c in [23,120,862,932] else .031)
        arena(s,pan,-2.2 if c in (120,134,311,345,475,975,994) else -.22)
        s.blur=1.33
    if c==0:
        s.cam=S(1+.22*e,1+.22*e,1)
        board(s,2.2,.2,.667)
        phone(s,0,0,1+.284*e)
        s.box(I,-3.6,-2.08,17,1.944,.412,.03,'231B39')
        s.text(I,'FINAL MATCH',-4.38,-1.81,17.1,1.,.111,'FCDD4D')
        s.text(I,'VANCE   VS   HERO',-3.67,-2.229,17.1,1.716,.146)
    elif c==23:
        s.cam=R(-11+9*e)
        actor(s,'v',-.5+e,-8.47+e,2.388,((-1.,-.23,-1.691,-.18),(.741,.447,.81,1.11)),lean=-4-7*e,face='Talk',turn=-18)
        vehicle(s,1.56+4*e,2.68+5*e**3,2.28,-21+10*e,True,-72,-2.2)
        s.glow=(.41,.422,.41+.25*sin(u*11))
        s.fx=u
    elif c in (60,77,99):
        k=1.12 if c==60 else (3.29+.53*u if c==77 else 3.82+.22*u)
        x=-2.61 if c==60 else -3.238+.48*e
        y=-3.34 if c==60 else .64-3.67*k
        a=1-min(1,(f-60)/22)
        vehicle(s,x+3.04*k+7*a,y+.38*k,2.67*k,6-4*u if c==60 else 24,True,-18,-4.7)
        actor(s,'i',x,y,k,((-.56,-.51,-.43,-1.),(.95,.38,1.43,.976)),
              lean=-6,turn=32,tilt=-3,rot=2,gesture='right palm',z=1.66)
        s.fx=a
        if 78<=f<87:
            shake(s,1)
            dust(s,x+k,y+.22,(f-78)/9,power=.61)
    elif c in (120,134):
        s.cam=R(10-20*e)
        y=-1.4+.78*e if c==120 else -.9-4.9*e
        actor(s,'v',1.5-3*e,y,1.004 if c==120 else 1.295,
              mix(UP,GUARD,e),lean=12,turn=-12,air=1,rot=10-22*e)
        s.fx=1
    elif c in (151,160):
        s.box(I,0,0,-7.6,14,8,.11,'576C9A')
        s.cam=R(-23+19*e)
        s.ball(I,0,0,-6.8,5.9,4.03,.09,'8E9DBC',0,0,0)
        s.ball(I,0,0,-6.55,5.846,3.991,.082,'556790',0,0,0)
        actor(s,'i',-1.79,-1.24,.565,GUARD,turn=22,rot=13)
        if c==160:
            pit(s,.84,-.29,1.33)
            dust(s,.84,.24,u,n=45,power=1,z=-1)
            shake(s,1-e)
        actor(s,'v',1.12,.41-1.22*e if c==151 else -1.39,.95,GUARD,rot=-32,air=1-e,bend=.58*e)
    elif c in (181,192):
        actor(s,'i',-.56,-9.86+u*.57,3.124,mix(IDLE,SHRUG,.53+u*.27),
              tilt=6*sin(f*.19),turn=24,gesture='open',face='Blink' if f in (189,190) else 'Base')
    elif 210<=c<=311:
        k=1.317 if c<232 else (1.62 if c<284 else 1.78)
        if c==311:k=2.54
        s.cam=R(4*sin(f*.17))
        y=-3.58 if c!=311 else -5.67
        pit(s,3.4,y+.19,1.35)
        swing=sin((f-210)*pi/13+(.91 if f<232 else 0.))
        push=abs(swing)**1.7
        x=2.071-1.01*push
        a=-1.63-.552*push
        shade(s,x,y,1.6)
        shade(s,a,y,1.4)
        actor(s,'i',a,y,k,mix(GUARD,DODGE,push),lean=5+23*push,
              turn=23,step=.55*push,tilt=-19*push,bend=.45*push,face='Blink' if push>.92 else 'Base')
        attack=STRIKE if swing>0 else ((-.77,-.38,-.522,.26),(-.28,.22,-1.351,.29))
        actor(s,'v',x,y,k*1.12,mix(GUARD,attack,push),lean=4+24*push,
              turn=-29,step=.501,bend=.249,face='Angry',z=2.3)
        if push>.605:
            trails(s,-.92,y+2.82*k,.51*push,10)
            s.fx=push*.51
    elif 330<=c<=456:
        pit(s,3,-3.19,1.47)
        angle=np.interp(f,[330,350,379,392,402,422,440,459],[0,0,-47,-11,36,56,97,112])
        k=1.11 if c in (345,352,376,385) else 1.51
        s.cam=R(5*sin(f*.147))
        # Anchor the pole at the moving fist.
        roll=10*sin(f*.119)+13
        grip=T(3.02,-3.144)@S(k*1.059)@T(0,1.81)@R(roll)@T(-1.54,.76)
        gx,gy=grip[:2,3]
        reach=.93 if c in (397,422,450) else 1.31
        if 397<=c<450:
            # The buckled end folds down when caught by the second performer.
            hx=-3.15+k*(1.4*cos(radians(13))-3.062*sin(radians(13)))
            hy=-3.34+k*(1.4*sin(radians(13))+3.062*cos(radians(13)))
            bend=(hx-.53,hy+.11,2.88)
            stick(s,I,(gx+.87,gy-.32,2.541),bend,.173,'A49CBE',.021)
            tip=(hx-1.24,hy-3.86,2.81)
            stick(s,I,bend,tip,.142,'847D9E',.021)
            lamp=T(*tip)@R(-7)
            s.box(lamp,0,0,0,1.097,.628,.137,'241D34')
            for xx in [-.662,0,.662]:
                for yy in [-.293,.293]:
                    s.box(lamp,xx,yy,.207,.266,.213,.052,'FFF4C0')
        else:
            lightpole(s,gx+.65*sin(radians(angle)),gy-.65*cos(radians(angle)),reach,angle)
        if f>=397:
            s.cam=s.cam@T(.24+.19*sin(.08*f),-.42)@S(1.24,1.24,1.)
        if 397<=f<424:
            for j in range(3):
                streak=R(angle-90+j*2)
                s.box(T(gx,gy,-1)@streak,-3.1,.035*j,0,2.55,.015,.016,'CADAF1')
        stop=max(0,min((f-381)/23,1))
        actor(s,'i',-3.15,-3.34,k,mix(IDLE,((-.64,-.4,-.58,-1),(.89,.29,1.4,.49)),stop),
              lean=stop*13,turn=22,bend=.233*stop)
        actor(s,'v',3.02,-3.144,k*1.059,CROSS,turn=-37,step=.5,lean=roll)
        if c==450:actor(s,'v',1.09,-14.4,4.65,GUARD,z=9,turn=-22,face='Talk')
        if 391<f<422:s.fx=1.
    elif c in (466,475,488,496,518,540,548):
        if c>=488:
            city(s,pan=-f*.164)
            for i in range(4):
                vehicle(s,-7+i*4,-2.72,.803,paint=['974451','C99538','336490','635280'][i],z=-4.3)
        s.cam=R(12*sin(f*.161))
        if c>=540:
            s.box(I,-1.,.52,-3,3.221,3.74,.341,'215572')
            s.text(I,'07   BUS STOP',-.93,3.39,-2,2.705,.333)
            s.box(I,-1,-1.845,-1.8,2.52,.15,.13,'9F6754')
        if c in (488,496,518,548):
            t=(f-488)/52 if c!=548 else (f-548)/34
            dust(s,-.71,.38,.075+1.11*t,n=96,power=1.78,z=2.83)
            # A breaking facade behind the impact, bricks travelling outwards.
            rng=Random(54)
            for j in range(8):
                for i in range(7):
                    x0,y0=(j-3.5)*.91,(i-3.)*.869
                    spd=.32+rng.random()
                    dt=max(0,t-hypot(x0,y0)*.064)
                    x=x0*(1+dt*spd*2.4)
                    y=y0*(1+dt*spd*1.35)-dt*dt*3.74
                    s.box(I,x-.46,y,-1.+dt*spd,.43,.411,.27,
                          ['564C6A','867599','996B72','61738F'][j%4],dt*84*spd,1)
            shake(s,1-e)
        k=1.504 if c in (466,488) else 1.19
        x=.744-1.632*e
        actor(s,'i',x-.825,-2.84,k,DODGE,lean=12,turn=15,air=1.,rot=5+u*18)
        actor(s,'v',x+.677,-2.831,k,CROSS,lean=21,turn=-46,air=.85,z=2.201)
        s.fx=.78
    elif 582<=c<=623:
        city(s,pan=4.55+e*2,shop=True)
        s.water=0 if c in [600,623] else .133
        s.blur=1.4
        k={582:1.14,600:3.763,611:1.442,623:2.367}[c]
        y={582:1.6-4.51*e,600:-2.92,611:-2.9,623:-6.43}[c]
        actor(s,'i',-1.073+1.96*e,y,k,mix(DODGE,IDLE,e),
              lean=14-9*e,turn=-17,step=.93-u*.728,air=1-e if c==582 else 0,
              bend=.79*(1-e),face='Blink' if u<.31 else 'Base')
        if c<=611:dust(s,0,-2.33,u+.2,31,1.09,z=2.21)
    elif c==638:
        city(s,pan=2.72-u)
        s.water=0.
        s.box(I,4,.5,-3,2.941,3.98,.14,'193355')
        s.text(I,'07',5.25,1.31,-2,1.65,1.34,'EEA739')
        actor(s,'v',3.431,-6.817,2.285,mix(STRIKE,SHRUG,e),turn=-29,
              tilt=8-19*u,face='Talk' if f%7<5 else 'Base')
        lines=['WHY'] if f<643 else ["WHY WON'T YOU"]
        if f>=655:lines.append('FIGHT BACK?!')
        sign(s,-2.82,2.07,lines,4.165,1.455)
    elif 676<=c<=817:
        city(s,pan=-.163*f)
        for j in range(4):
            vehicle(s,-7.+4.6*j,-2.35,.811,paint=['C44551','E9AB49','33639D','393551'][j],z=-4)
        s.water=.132
        if c==676:
            actor(s,'v',4.41-7.31*e,-2.75+pulse(u)*1.24,1.3,RUN,lean=29,air=1,turn=-34,phase=u*8)
            s.cam=R(9-16*e)
        elif c in (714,725):
            stands(s,0,1.+u,.96,3)
            actor(s,'v',.37,-2.46,1.22,mix(IDLE,UP,e),bend=.46*(1-e))
        elif c in (738,749,805):
            s.cam=R(14-21*e if c==738 else 3*sin(u*4))
            stands(s,.65-e,-.87,2.18 if c!=738 else 1.45,2,True)
            if c==738:dust(s,-3.,0.,e,27,1.32)
        elif c==779:
            platform_y=1.642-1.801*e
            stands(s,-4.947+.22*u,platform_y,1.428,-5*e)
            actor(s,'i',1.719,-3.638,1.356,
                  ((-.956,.02,-1.339,.846-1.121*e),(-.176,.146,-.94,.517-.813*e)),
                  turn=-62,lean=16*e,step=.162,bend=.597*e)
            s.cam=T(1.53,-.239,0)@S(1.117,1.117,1.)
            s.water=.067
        else:
            s.cam=R(-7+7*e)
            stands(s,-3.86,.89-3.47*e,1.53,-5)
            actor(s,'i',-.153,-2.742,1.46,mix(UP,STOP,e),step=.622,lean=16,turn=-41,bend=.77*e)
    elif c in (840,862,888):
        s.fx=.72
        if c==840:
            actor(s,'v',1-u*1.6,-6.785,2.37,GUARD,turn=-24,lean=8+9*e,face='Talk')
        else:
            actor(s,'v',4.16-7.91*e,-3.392+pulse(u),1.24,RUN,lean=29,phase=u*11,turn=-40,air=.473)
            trails(s,2.-6*e,0,1.53,18,'84DEF4')
    elif c in (896,912,925,932):
        k=2.145 if c==896 else (4.202 if c==912 else 1.58)
        p=min(1,(f-896)/39.)
        x=0 if c<925 else -2.331
        y= -3.512 if c>=925 else ( -6.548 if c==896 else -10.3)
        pose=mix(GUARD,((-1.,-.46,-1.281,-.094),(.89,.12,1.214,.46)),p)
        if c==932:pose=mix(pose,((-.67,-.45,-.781,-.931),(1.137,.067,1.728,.15)),e)
        actor(s,'i',x,y,k,pose,lean=-12*p+u*5,turn=24,bend=.216,face='Angry')
        if c>=925:actor(s,'v',4.-2.*e,-3.661,1.772,GUARD,turn=-29,step=.447)
        hand_index=0 if c!=932 else 1
        hx,hy=pose[hand_index][2:]
        moving=T(x,y)@S(k)@R(-12*p+u*5)@T(hx,2.631+hy)
        center_x,center_y=moving[:2,3]
        s.glow=(.5+center_x/16,.5+center_y/9,1.35+p)
        trails(s,center_x,center_y,.61,22*sin(f*.37),'FFAC33')
        s.fx=p*.8
    elif c in (940,946,962,975,994):
        if c==940:s.flash=1-e
        if c<=975:board(s,3.32-3*e,.835,1.021 if c<962 else 1.963)
        if c<=962:
            actor(s,'v',-3.3+6.1*e,2.11*e,.835-.44*u,DODGE,rot=270*e,air=1)
            trails(s,-2+4*e,.2+2*e,2.11,25,'FFE5BB')
        if c>=962:
            if c==962:
                s.ball(I,.05,.73,1.,.4+3.*e,.21+2.08*e,.11,'241A3B',0,0,0)
            else:
                rng=Random(128)
                t=(f-975)/45
                for i in range(25):
                    x0=rng.uniform(-8,8)
                    s.box(I,x0*(1+.52*t),3.67+rng.random()-.5*t-t*t*rng.random()*5.,
                          -.42,.28+rng.random()*.53,.14+rng.random()*.46,.11,
                          rng.choice(['615E89','3F3856','7E7D99']),x0*t*41,1)
            dust(s,0,1.3,.32+e,n=106,power=2.31,bright=c==962)
            shake(s,.82*(1-e))
        if c==994:
            for j in range(3):phone(s,-5.1+5.54*j,-3.437+.17*sin(j+u*4),.388,6*sin(j*4))
    elif c==1020:
        k=1.41+2.28*e
        actor(s,'i',-.628,-3.61-8.64*e,k,((-.67,-.45,-.755,-.963),(1.137,.067,1.728,.15)),
              lean=1,turn=23,face='Blink' if f>1050 else 'Base')
        if f>=1051:s.flash=(f-1051)*.192
