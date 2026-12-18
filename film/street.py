"""Street backlot. Placement uses the 192 x 108 camera grid of the contact sheets."""
from blocking import *

def roadbed(s,base=-2,level=.205):
    s.water=level
    s.box(I,0,base-3.8,-8.3,21,3.83,.11,'4B445D',lit=3)
    for j in range(3):
        s.box(I,0,base-.02-.083*j,-8.16,21,.02,.018,['87728D','3B3450','B99571'][j])
    for y in [-3.47,-3.54]:
        s.box(I,0,y,-8.05,20,.019,.01,'EEAE6D',-2)

def avenue(s,pan=0,side=1,close=1,pitch=0):
    # Storefront modules grow with distance from the vanishing point.
    s.sky=('13142F','665980')
    roadbed(s,-1.52,.225)
    tags=['HONEY BAKERY','LUNA   RECORDS','ARCADE','CORNER MARKET','MOON CAFE']
    for i in range(-6,7):
        ix=i-int(pan//7)
        x=i*7+pan%7
        if abs(x)>19:continue
        k=close*(1+side*x*.047)
        q=T(x,-1.643-side*x*.057+pitch,-14+side*x*.22)@S(1,k,1)
        m=I.copy()
        m[1,0]=side*.125
        q=q@m
        tint=['955736','79575F','3E6082','88603B','356468'][ix%5]
        s.box(q,0,4.,0,3.55,5.71,.2,'403855')
        for j in range(6):
            xx=j*1.118-2.8
            s.box(q,xx,5.91,.28,.454,.82,.051,'1A182F')
            s.box(q,xx,5.92,.39,.376,.729,.033,'EEAE71' if (ix+j)%3 else '44456E',lit=2)
            s.box(q,xx,5.97,.426,.016,.725,.011,'33223D')
        s.box(q,0,4.22,.34,3.486,.506,.098,'191C36')
        s.text(q,tags[ix%5],0,4.25,.49,2.61,.305,'FFDB89' if ix%2 else '9FF7FF')
        for y in [3.52,3.639,4.77]:
            s.box(q,0,y,.51,3.482,.03,.034,'FFE4B7')
        for j in range(5):
            u=-2.78+j*1.39
            s.box(q,u,1.851,.37,.679,1.637,.026,tint,lit=2)
            s.box(q,u,1.49,.426,.622,.48,.032,'463648',lit=2)
            for h in [0.98,1.44,1.92,2.706]:
                s.box(q,u,h,.466,.696,.023,.024,'49333F')
            s.box(q,u-.699,1.74,.52,.045,1.746,.09,'231C33')
            s.box(q,u+.316,2.693,.46,.095,.685,.025,'AA8469' if ix%2 else '588093',-18)
        s.box(q,0,.367,.478,3.463,.294,.151,'39324B')
        s.box(q,2.625,1.668,.55,.654,1.63,.037,'211F39')
        s.box(q,2.625,1.816,.61,.581,1.407,.018,'4A4A6F',lit=2)
        s.box(q,2.625,2.094,.66,.443,.37,.021,'D07759')
        s.text(q,'OPEN',2.625,2.106,.691,.377,.153,'FFED99')
        s.box(q,0,0,.41,3.55,.149,.38,'696381')
        for d in [-1,1]:
            s.box(q,d*2.,.393,.817,.201,.28,.156,'864A47')
            for a in [-27,0,22]:
                s.shape('lock',q,d*2.-a*.006,.821,.803,.081,.342,.06,'247878',.018,a)
    for i in range(-2,3):
        x=(pan*1.33+1.95)%8+i*8
        s.box(I,x,1.02,-6.5,.083,3.52,.07,'20213C')
        s.box(I,x,3.26,-6.413,.114,.16,.041,'D39047')
        s.box(I,x,-2.2,-6.43,.19,.353,.121,'2D273E')

def parking(s,pan=0):
    city(s,pan=pan)
    roadbed(s,-1.6,.249)
    for i in range(-4,4):
        x=pan%3.42+i*3.42
        if abs(x)>11:continue
        m=T(x,-2.071,-4.016)
        col=['273D6B','933548','2D374A','AA6E36','304689'][(i-int(pan//3.42))%5]
        for d in [-1,1]:
            s.shape('block',m,d*.972,.15,0,.217,.29,.146,'191528',.057)
        s.shape('block',m,0,1.38,0,1.064,.415,.317,col,.028)
        s.box(m,0,1.448,.353,.941,.277,.039,'242840',lit=2)
        s.shape('block',m,0,.733,.29,1.31,.488,.31,col,.02)
        s.box(m,0,.37,.622,1.339,.084,.072,'29223A')
        for d in [-1,1]:
            s.box(m,d*.915,.895,.607,.279,.103,.042,'EF5146')
            s.box(m,d*.896,.912,.66,.197,.019,.032,'FFE390')
        s.box(m,0,.557,.62,.312,.114,.036,'FFF1CA')
        s.text(m,'BT  218',0,.555,.688,.239,.061,ink)

def shelter(s,x,y,k=1):
    m=T(x,y,-2)@S(k,k,.8)
    s.box(m,0,.686,0,3.541,2.891,.12,'1A3650',lit=2)
    for j in range(5):
        s.box(m,-3.48+j*1.73,.721,.15,.044,2.93,.053,'526E9B')
    s.box(m,0,3.44,.29,3.888,.677,.17,'28467A')
    s.text(m,'07   BUS STOP',0,3.56,.553,3.274,.452,'FFF3AE')
    s.box(m,0,2.767,.39,3.777,.043,.19,'90E8FC')
    s.box(m,0,-1.23,.31,3.204,.088,.215,'935841')
    s.box(m,2.46,1.04,.24,.707,1.43,.054,'DBD8CC')
    for j in range(8):
        s.box(m,2.438,2.015-j*.235,.334,.52,.026,.029,'574D64',-11 if j<4 else 0)
    s.box(m,-1.67,.716,.28,1.01,1.132,.11,'FFAE44')
    s.text(m,'07',-1.67,.716,.439,.851,.713,'251B45')

def rubble(s,x,y,k=1):
    m=T(x,y,-3.12)@S(k)
    for i in range(7):
        s.box(m,0,i*.976,.02,.681,.486,.41,'554B6A' if i!=4 else 'D58846',2*sin(i),.82)
    for i in range(4):
        s.box(m,1.11+i*.58,.12*sin(i),.439,.361,.212,.112,'6A5974',17*i,1)


def produce_shop(s,offset,scale=1.,sign_y=0,angle=0):
    # Aisles and produce bins at the corner store, with a second plane of glazing.
    m=T(offset,sign_y,-5.83)@R(angle)@S(scale,scale,1.)
    s.box(m,-.85,1.278,0,5.796,3.876,.18,'403648')
    s.box(m,-.85,.41,.231,5.684,2.032,.024,'B57461',lit=2)
    s.box(m,-.84,3.456,.263,5.812,.967,.113,'15505D')
    for y in (2.773,3.928,4.019):
        s.box(m,-.84,y,.393,5.821,.024,.038,'F9CE86')
    s.text(m,'CORNER MARKET',-.781,3.383,.431,4.896,.407,'FCD98C')
    for j in range(7):
        s.box(m,-5.93+1.76*j,2.317,.421,.753,.099,.065,'FFE1A0')
    for r in range(4):
        h=1.657-r*.614
        s.box(m,-1.937,h-.252,.395,4.39,.057,.043,'6C4545')
        for j in range(22):
            x=-6.093+j*.393
            color=['DF8353','E7AA56','749785','6A92A5','B36877'][(r*3+j//3)%5]
            s.box(m,x,h,.493,.163,.222,.046,color,lit=2)
            s.box(m,x,h-.029,.568,.118,.051,.019,'FFDA8A')
    for i in range(5):
        s.box(m,-6.48+i*2.23,.42,.631,.059,2.044,.033,'333448')
    s.box(m,3.64,.345,.47,1.042,2.039,.129,'2B333D')
    for i in [-1,1]:
        s.box(m,3.64+i*.49,.38,.667,.43,1.863,.038,'5F565E',lit=2)
        s.box(m,3.64+i*.148,.32,.794,.026,.316,.029,'FFDFB9')
    for j in range(3):
        q=m@T(-5.23+j*2.897,-1.815,1.217)
        s.box(q,0,.59,.1,1.408,.624,.14,'97503B',lit=2)
        for i in range(4):
            s.box(q,0,.14+.278*i,.263,1.406,.124,.047,'B66D46')
        s.box(q,0,.821,.361,.371,.182,.016,'FBE099')
        s.text(q,'$ 2.99',0,.817,.388,.324,.111,'693B31')
        for i in range(17):
            s.ball(q,-1.167+i%9*.286,1.203+.172*(i//9),-.135*(i//9),.167,.163,.144,
                   ('D9A043','80AF51','DE7635')[j],.026)
