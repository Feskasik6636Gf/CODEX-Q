"""Arena, elevated stands, city blocks, storefronts, grocery and vehicles."""
from cast import *
from random import Random

def arena(s,pan=0,pitch=0,zoom=1):
    s.sky=('12102C','444884')
    q=T(pan%5,pitch,-10)@S(zoom,zoom,1)
    for j in range(3):
        y=-1.36+j*2.37
        for u in range(-5,5):
            x=u*5
            s.box(q,x,y,0,2.515,1.16,.08,'28234B')
            for i in range(11):
                s.box(q,x-2.45+i*.47,y+.677,.21,.163,.24,.01,
                      ('E5A04D','BA4635','335780','EFB761')[(i+u+j)%4])
            s.box(q,x,y-.783,.25,2.52,.23,.025,'312045')
            s.box(q,x,y-.793,.35,1.4,.137,.02,'944059' if (u+j)%2 else '3B64A3')
            s.text(q,'ALL STAR ARENA',x,y-.8,.515,1.04,.092,'EFE4D6')
            s.box(q,x,y-.536,.45,2.51,.013,.012,'72AAD7')
            if u%2:
                s.box(q,x+1.,y,.62,.032,1.21,.016,'524B81')
    # Rows of coloured shirts in the stands. Reuse the seat pattern as the camera pans.
    if not hasattr(arena,'seats'):
        rng=Random(7)
        arena.seats=[(x/6+.04*rng.random(),y/6, rng.choice(
          ['454E80','864964','55355C','4B4C71','77465A','435898','8B7BA0','9699C0']))
          for y in range(5) for x in range(-106,88)]
    for j in range(3):
        for x,y,c in arena.seats:
            if abs((x*zoom+pan%5))<10:
                s.box(q,x,-1.77+j*2.37+y,.142,.062,.061,.02,c)
    for i in range(-10,9):
        s.box(q,i*1.74,5.70,.21,.034,1.81,.02,'777EAE',-i*3)
        s.box(q,i*1.74,5.0,.35,.672,.071,.04,'C8E6FF')
    s.box(q,0,-6,.85,27,3.88,.02,'535D89')
    s.box(q,0,-2.19,.98,28,.049,.02,'DA9297')
    for j in range(-34,34):
        s.box(q,j*.482,-2.195,1.1,.084,.071,.01,'28213B',41)
    for j in range(7):
        s.box(q,0,-2.46-j*.635,1.04,26,.012,.01,'797694')
    s.ball(q,-(pan%4),-4.45,1.23,5.68,.924,.044,'B1B4CF',0,0,0)
    s.ball(q,-(pan%4),-4.45,1.3,5.51,.867,.044,'636C97',0,0,0)

def board(s,x,y,k,z=-3):
    m=T(x,y,z)@S(k,k,.65)
    s.box(m,0,0,0,3.66,1.98,.146,'100F26')
    s.box(m,0,0,.18,3.5,1.84,.04,'A7D8FE')
    s.box(m,0,0,.24,3.44,1.783,.01,'191632')
    s.text(m,'VANCE   VS   HERO',0,.91,.31,2.787,.256)
    s.text(m,'00   :   00',0,-.588,.316,2.386,.556)
    for x in [-3.1,3.1]:
        s.box(m,x,-4,-.09,.095,2.2,.11,'3F365A')

def phone(s,x,y,k,a=0):
    q=T(x,y,16)@R(a)@S(k,k,.5)
    for d in [-1,1]:
        s.box(q,0,d*3.458,0,6.111,.178,.07,'131024')
        s.box(q,6.053*d,0,0,.18,3.622,.069,'131024')
        s.box(q,5.852*d,0,.083,.014,3.321,.015,'9D88B6')
        s.shape('limb',q,6.105*d,-2.89,.25,.592,1.73,.531,'30243D',.055,-d*6)
    s.box(q,-4.806,2.843,.1,.66,.216,.03,'C0264D')
    s.text(q,'LIVE',-4.80,2.83,.215,.39,.104,'FFFFFF')

def city(s,pan=0,shop=False,warm=False,road=False):
    s.sky=('D07583' if warm else '191635','FFCA89' if warm else '665180')
    s.water=.166
    far=T((pan*.39)%13,0,-16)
    for i in range(-13,8):
        h=2.95+sin(i*31.)*1.44
        x=i*2.18
        s.box(far,x,-1+h*.6,0,1.056,h,.043,'AC6B79' if warm else '2E254B')
        for j in range(4):
            for r in range(8):
                if r*.7>2*h:break
                s.box(far,x-.736+j*.505,-.94-.4*h+r*.694,.153,.129,.185,.019,
                  ('BB8A9B','FFE6A4','D48970','8C6A8A')[(i*j+r+i)%4] if warm else
                  ('594F7D','8BB4DB','FFCD7D','BD798C','3D3767')[(i*j+r+i)%5])
    s.box(I,0,-4.97,-7.,29,3.07,.09,'A67773' if warm else '514B68')
    for y in (-2.129,-2.187,-3.62):
        s.box(I,0,y,-6.75,19,.017,.011,'EFB277')
    if road:
        for d in [-1,1]:
            for i in range(11):
                z=i*.108
                q=T(d*(1.18+.082*i*i),-.071-i*.184,-11+i*.48)@S(.12+.022*i*i)
                s.box(q,2*d,1,.1,2,2.442,.27,'754559' if i%2 else '946378')
                s.box(q,d*1.6,.04,.45,1.52,1.27,.1,'443D5B')
                for j in range(4):
                    s.box(q,(.4+j*.573)*d,.12,.61,.228,1.09,.07,'EAA870')
                s.box(q,-.09*d,.68,.65,.043,1.99,.1,'372C45')
                s.box(q,-.09*d,2.572,.73,.136,.065,.121,'FFF2BD')
            s.box(I,d*2,-2.5,-5,.039,3.298,.07,'F7B277',d*37)
        return
    if shop:
        signs=['HONEY BAKERY','CORNER MARKET','LUNA   RECORDS','ARCADE','MOON CAFE']
        for i in range(-4,5):
            x=i*8+pan
            if abs(x)>17: continue
            m=T(x,0,-12)
            s.box(m,0,1.3,0,3.99,3.453,.21,'653F55')
            for j in range(6):
                x=-3.29+j*1.302
                s.box(m,x,3.87,.328,.504,.598,.045,'2B2C4D')
                s.box(m,x,3.86,.41,.43,.531,.033,'FFCD8F' if j%3 else '9A7184')
                s.box(m,x,3.88,.51,.023,.59,.06,'49354E')
            s.box(m,0,1.96,.59,3.885,.52,.054,'164657' if warm else '4B2C4A')
            s.text(m,signs[(i+1)%5],0,1.986,.702,3.42,.287,'FFE6A5')
            for j in range(3):
                y=1.421-j*.127
                s.box(m,0,y,.643,3.924,.02,.045,'EAC481')
            s.box(m,0,-.428,.48,3.884,1.57,.055,'322C46')
            for j in range(5):
                s.box(m,-3.07+1.48*j,-.388,.604,.639,1.375,.04,
                       ['B68278','E5A769','D28779','BF8177','754960'][j])
            for r in range(3):
                y=.53-.61*r
                for j in range(22):
                    s.box(m,-3.49+j*.257,y,.709,.1,.16,.02,
                          ('DE655B','B2BB7F','75A6A3','ECBB74')[(i+j*r+j+r)%4])
                s.box(m,-.72,y-.21,.75,2.9,.036,.021,'654B59')
            for j in range(6):
                s.box(m,-3.82+1.486*j,-.31,.833,.071,1.506,.045,'392D43')
            s.box(m,2.86,-.36,.88,.48,1.48,.05,'273542')
            s.box(m,2.87,.219,.952,.39,.739,.02,'65949E')
            s.text(m,'OPEN',2.87,.45,1.023,.321,.133)
            s.box(m,-.603,-1.65,1,3.1,.32,.18,'945347')
            for j in range(17):
                s.ball(m,-3.45+.35*j,-1.31,1.093,.186,.177,.126,
                  ('E69235','DF5C40','72A456')[(j//3)%3])
    for j in range(-4,5):
        x=pan%6+j*6
        if abs(x)>10: continue
        s.box(I,x,1.,-5.77,.091,3.08,.131,'302639')
        s.box(I,x,3.9,-5.44,.319,.129,.142,'FFE197')
        s.box(I,x,-1.7,-5.41,.189,.39,.16,'473245')

def market(s,shift=0):
    m=T(shift,0,-9)
    s.sky=('E69F7F','B08268')
    s.box(m,0,0,0,26,7,.11,'41838D')
    for j in range(-4,5):
        s.box(m,j*2.726,1.54,.22,1.284,2,.034,'F4AD7A')
        s.box(m,j*2.726,1.05,.26,1.275,1.34,.037,'E7A18A')
    for i in [-1,1]:
        q=m@T(i*5.54,0,.72)
        s.box(q,0,0,.11,2.,3.56,.13,'1A4158')
        s.text(q,'MARKET',0,3.026,.292,1.35,.32)
        for j in range(5):
            for r in range(5):
                x,y=j*.74-1.516,r*1.039-2.15
                s.shape('drum',q,x,y,.32,.275,.385,.251,
                        ('F8DB7B','D26960','85BC7C','64C3C8')[(j*r+r+j)%4],.03)
                s.box(q,x,y,.61,.196,.122,.024,'FFEBB0')
            s.box(q,0,j*1.039-2.61,.68,1.99,.066,.04,'D29250')
    s.box(I,0,-4.194,3.8,17,1.626,.07,'D79862')
    s.box(I,0,-2.579,3.87,17,.057,.02,'FFD58D')
    s.box(I,5.33,-2.64,4.16,1.895,.69,.17,'388997')
    s.box(I,5.3,.063,3.1,1.64,.757,.09,'203750')
    s.box(I,5.3,-1.01,3.01,.093,1.49,.056,'17283D')
    s.text(I,'$ 2.99',5.3,.09,3.23,1.24,.361,'96FDA0')
    for j in range(7):
        s.box(I,3.95+.459*j,-2.03,4.39,.151,.134,.093,'BDFADE')

def vehicle(s,x,y,k,angle=0,bus=False,yaw=0,z=1,paint='158999'):
    q=T(x,y,z)@R(angle)@S(k,k,min(k,1.4))@Y(yaw)
    c='D49532' if bus else paint
    side='FBC450' if bus else '31ABC6'
    # Side and front assemblies share a real three-dimensional chassis.
    s.shape('block',q,0,1.33,-1.99,1.155,1.11,2.88,c,.029)
    s.box(q,0,1.09,-1.994,1.17,.064,2.894,'FFEAB4')
    if bus:
        for j in range(7):
            z0=-4.36+j*.866
            s.box(q,0,1.897,z0,1.178,.426,.417,'13182B')
            s.box(q,0,1.939,z0,1.194,.369,.376,'3B6081',lit=2)
        for d in [-1,1]:
            s.box(q,1.202*d,.939,-2.01,.012,.263,1.71,'21182C')
            s.box(q,1.212*d,1.184,-2.01,.014,.019,1.75,'FFC769')
            s.box(q,1.212*d,.704,-2.01,.014,.019,1.75,'FFC769')
            s.box(q,1.18*d,1.214,.17,.034,.945,.356,'252332')
            for j in [-1,1]:
                s.box(q,1.22*d,1.394,.172+j*.149,.036,.765,.125,'426077',lit=2)
            s.box(q,1.216*d,.465,-2.127,.043,.048,2.691,'322337')
            for j in range(4):
                s.box(q,1.208*d,.538+j*.05,-1.963,.013,.011,2.218,'BA7538')
        for d in [-1,1]:
            s.text(q@T(d*1.245,.944,-1.99)@Y(d*90),'CITY TRANSIT',0,0,0,1.563,.196)
    else:
        for d in [-1,1]:
            a=q@T(d*1.196,1.69,-2.6)@Y(d*90)
            s.text(a,'DAILY BREAD',0,0,0,1.297,.208)
            s.box(a,0,.369,0,.771,.031,.023,'FFC455')
    s.shape('block',q,0,1.36,1.1,1.18,1.24,.751,c,.034)
    s.box(q,0,1.892,1.867,1.087,.497,.049,'1E2941')
    s.box(q,0,1.91,1.921,.993,.409,.024,'38506A')
    s.box(q,0,2.251,1.959,.994,.044,.024,'5596A9')
    s.box(q,0,1.786,1.965,.035,.362,.021,'20283E')
    for j in range(2):
        s.box(q,.409-1.066*j,1.826,1.984,.357,.028,.009,'192437',22-45*j)
    if not bus:
        s.box(q,0,2.651,1.29,1.135,.05,.38,'CBD2DA')
        for j in [-.796,-.367,.367,.796]:
            s.box(q,j,2.608,1.973,.063,.025,.025,'FFC868')
    for d in [-1,1]:
        s.shape('block',q,.548*d,1.78,1.954,.185,.248,.022,'B28260',.09)
        s.shape('sweater',q,.516*d,1.789,1.971,.284,.258,.035,'A47352',.051,shade=.31)
        s.shape('sweater',q,.516*d,2.137,1.956,.15,.085,.04,'A46C48',.08,shade=.29)
        s.box(q,d*.862,.873,1.921,.188,.152,.034,'FFF6C8')
        s.box(q,d*.862,.63,1.921,.179,.032,.044,'FEB53F')
        s.box(q,d*.497,1.624,1.992,.238,.031,.042,'2E3D4A')
        s.box(q,d*1.267,1.76,1.344,.114,.262,.168,'182339')
    if not bus:
        for j in range(16):
            t=j*pi/8
            s.box(q,.418+.223*sin(t),1.565+.223*cos(t),2.02,.056,.031,.02,'20192B',-degrees(t))
        s.box(q,.424,1.548,2.026,.224,.022,.02,'20192B')
        for d in (-1,1):
            s.box(q,d*1.209,.445,-2.011,.064,.174,1.27,'9898AC')
            for j in range(3):
                s.box(q,d*1.241,.363+j*.085,-2.011,.035,.014,1.24,'5A5576')
    s.box(q,0,1.326,1.916,1.15,.055,.028,'FFF4C5')
    s.shape('block',q,0,.825,1.962,.65,.372,.061,'14172B',.057,shade=0)
    for i in range(4):
        s.box(q,0,.55+i*.161,2.034,.589,.016,.009,'506082')
    s.shape('block',q,0,.948,2.074,.125,.101,.039,'FFF3CF')
    s.box(q,0,.953,2.127,.069,.064,.016,'27A3B2')
    s.box(q,0,.278,1.927,1.22,.105,.107,'555D70')
    s.box(q,0,.276,2.05,.31,.103,.012,'FFD477')
    s.text(q,'BT  218',0,.283,2.081,.229,.056,'2D1D31')
    if bus:s.text(q,'DOWNTOWN',0,2.399,1.98,.613,.091)
    for sx in (-1,1):
        for u in (-3.75,.96):
            wheel=q@T(sx*1.089,.203,u)@R(90)
            for a,b,col in [(0,.438,ink),(-.172*sx,.291,'8B8C96'),(-.181*sx,.207,'524D64'),(-.202*sx,.124,'FBC563')]:
                s.shape('drum',wheel,0,a,0,b,.171,b,col,.033)
