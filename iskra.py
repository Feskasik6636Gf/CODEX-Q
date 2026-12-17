"""Build Iskra using custom sections and quads. Run in Blender with -P iskra.py."""
import math
import sys
from math import sin, cos, pi, sqrt
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
bpy.ops.wm.read_factory_settings(use_empty=True)
from studio import cel, flat, outline, scene, layout

skin = cel('Plum charcoal', '271C33', '3B3043', '403549', 'B78D83')
night = cel('Midnight twill', '191427', '272337', '2E293E', 'A58878')
fleece = cel('Iris fleece', '382877', '6149CD', '7058DA', 'F3AF74')
knit = cel('Indigo knit', '30216B', '5940BF', '684DD1', 'F0AF71')
fold = cel('Turned cuff', '2F205E', '493297', '5038A7', 'DA926E')
rib = flat('Rib stitch', '352368')
shade = flat('Brim shade', '261A30')
hair = cel('Aubergine', '21162A', '472A4A', '573555', 'DA9970')
white = cel('Canvas', 'AAA0BF', 'F5EDF1', 'FFF5EB', 'FFE1AA')
saffron = flat('Saffron', 'FFC857')
porcelain = cel('Earphones', 'B1A5C7', 'FAEEDC', 'FFF4EB', 'FFD995')
seam = flat('Deep seam', '39277E')
ink = flat('Graphic ink', '1B1329')
cream = flat('Vanilla', 'FFF0CE')
tracing = flat('Reflected light', '5A4D6E')
parts = {}
sides = [(-1, '.R'), (1, '.L')]


def build(name, vertices, faces, mat, bone, width=0, sub=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    data.materials.append(mat)
    for face in data.polygons:
        face.use_smooth = True
    parts[obj] = bone
    if sub:
        mod = obj.modifiers.new('Surface', 'SUBSURF')
        mod.levels = mod.render_levels = sub
    if width:
        data.materials.append(outline)
        shell = obj.modifiers.new('Ink • Inverted Hull', 'SOLIDIFY')
        shell.thickness = width*1.62
        shell.offset = 1
        shell.use_flip_normals = True
        shell.material_offset = 1
        shell.use_rim = False
    return obj


def rings(name, sections, mat, bone, width=.014, sub=1, close=True):
    count = len(sections[0])
    vertices = [tuple(p) for sec in sections for p in sec]
    faces = []
    for i in range(len(sections)-1):
        for j in range(count):
            a = count*i + j
            b = count*i + (j+1) % count
            faces.append((a, b, b+count, a+count))
    if close:
        faces += [tuple(reversed(range(count))), tuple(range(len(vertices)-count, len(vertices)))]
    return build(name, vertices, faces, mat, bone, width, sub)


def power(a, k):
    return math.copysign(abs(a)**k, a)


def loft(name, profile, mat, bone, width=.014, sub=1, n=32, exponent=1):
    # Rows: z, half-width, half-depth, optional X and Y of the section centre.
    sections = []
    for z, rx, ry, *center in profile:
        x, y = (center + [0, 0])[:2]
        sections.append([(x+rx*power(sin(t), exponent), y-ry*power(cos(t), exponent), z)
                         for t in (2*pi*i/n for i in range(n))])
    return rings(name, sections, mat, bone, width, sub)


def sweep(name, path, mat, bone, width=0, sub=1, axis=(0, -1, 0), n=12):
    # A moving elliptical cross-section, with optional taper and twist.
    points = [Vector(p[:3]) for p in path]
    sections = []
    for i, p in enumerate(points):
        tangent = (points[min(i+1,len(points)-1)] - points[max(i-1,0)]).normalized()
        u = tangent.cross(Vector(axis)).normalized()
        v = tangent.cross(u)
        a = path[i][3]
        b = path[i][4] if len(path[i]) > 4 else a
        sections.append([p + u*(a*cos(2*pi*j/n)) + v*(b*sin(2*pi*j/n)) for j in range(n)])
    return rings(name, sections, mat, bone, width, sub)


def line(name, points, radius, mat, bone, axis=(0,-1,0)):
    return sweep(name, [(*p, radius) for p in points], mat, bone, axis=axis, n=8)


def head():
    profile = []
    for i in range(1, 32):
        t = -pi/2 + pi*i/32
        radius = cos(t) * (1 + .07*sin(t))
        profile.append((3.79+.568*sin(t), .59*radius, .557*radius, 0, .014*sin(t)))
    loft('Face • concentric jaw loops', profile, skin, 'Head', .021, 1, 48)
    loft('Neck', [(3.00,.158,.145), (3.1,.15,.14), (3.28,.142,.14), (3.41,.16,.16)],
         skin, 'Neck', .012)
    # A loose knit watch cap. A slanted seam and a folded crown give it
    # a different profile from the straight hat with a pompom in the film.
    crown = [(3.951,.626,.607,0,.008),(4.035,.666,.64,0,.012),
             (4.163,.645,.63,.008,.036),(4.333,.563,.561,.033,.078),
             (4.444,.453,.457,.075,.115),(4.514,.33,.345,.118,.152),
             (4.551,.231,.233,.19,.179),(4.585,.149,.161,.24,.20),
             (4.616,.092,.10,.268,.218),(4.618,.041,.05,.281,.224)]
    loft('Slouched knit',crown,knit,'Head',.019,2,48)
    cuff = [(3.846,.624,.602),(3.855,.670,.647),(3.873,.682,.663),
            (3.997,.685,.668),(4.063,.659,.641),(4.074,.642,.626)]
    def course(t,z,x,y):
        return (x*sin(t),-y*cos(t),z+.048*sin(t)-.028*cos(t))
    sections = [[course(2*pi*j/64,z,x,y) for j in range(64)] for z,x,y in cuff]
    rings('Ribbed fold',sections,fold,'Head',.018,2)
    for j in range(34):
        t = (j+.38)*2*pi/34
        sweep('Rib', [(*course(t+.024,3.896,.686,.665),.001),
                      (*course(t+.01,3.965,.686,.668),.0065),
                      (*course(t,4.046,.676,.658),.003)],rib,'Head',n=6)
    line('Fold piping',[course(i*2*pi/80,4.061,.669,.65) for i in range(82)],
         .011,ink,'Head',(0,0,1))
    # Small stitched sunflower-yellow tag with two ink bars.
    def applique(name,t0,t1,z0,z1,depth,mat):
        vertices = [course(t,z,.685+depth,.667+depth) for z in (z0,z1)
                    for t in [t0+i*(t1-t0)/8 for i in range(9)]]
        build(name,vertices,[(i,i+1,i+10,i+9) for i in range(8)],mat,'Head')
    applique('Selvedge label',.62,.82,3.861,4.011,.007,saffron)
    for t in [.667,.727]:
        applique('Woven bar',t,t+.037,3.902,3.970,.011,ink)
    # A cropped wave under the cap. The longer comma of hair sits on one side.
    for s, suffix in sides:
        for k in range(2 if s<0 else 1):
            x = .503-.063*k
            y = -.233-.084*k
            sweep('Temple curl'+suffix, [(s*x,y,3.951,.104,.083),
                (s*(x+.014),y-.042,3.832,.089,.072),
                (s*(x-.014),y-.064,3.740+.028*k,.059,.049),
                (s*(x-.068),y-.059,3.637+.060*k,.004,.005)],hair,'Head',.007,2)
        # Ear buds follow the tilt of the head and serve as a target for the hand.
        sweep('Ear bud'+suffix, [(s*x,-.103,3.716,r,r) for x,r in
              [(.522,.059),(.563,.094),(.617,.095),(.655,.074),(.663,.045)]],
              porcelain,'Head',.012,2,n=24)
        sweep('Ear bud tail'+suffix,[(s*.618,-.105,3.695,.045),
              (s*.623,-.104,3.639,.043),(s*.626,-.095,3.575,.035),
              (s*.626,-.094,3.562,.029)],porcelain,'Head',.01,1)
        line('Ear bud light'+suffix, [(s*.665,-.117,3.708),(s*.666,-.085,3.720)],
             .013,saffron,'Head',(1,0,0))
    # A shadow band curved to the cheek rather than a detached flat mask.
    pts = []
    for j in range(6):
        for i in range(65):
            a = (i/64-.5)*pi*1.20
            z = 3.712 + .043*sin(a) - .057*cos(a) + j*.057
            h = (z-3.79)/.568
            r = sqrt(1-h*h)*(1+.07*h)
            pts.append(((.59*r+.006)*sin(a),.014*h-(.557*r+.006)*cos(a),z))
    build('Cast shade under brim',pts,[(i,i+1,i+66,i+65) for i in range(325)
                                     if i%65<64],shade,'Head')


def face_y(x, z, offset):
    h = (z-3.79)/.568
    return .014*h - .557*sqrt(max(.001, (1-h*h)*(1+.07*h)**2 - (x/.59)**2)) - offset


def expression_panel(label, s, kind, material, offset):
    # All contours are grids projected onto the face; shape keys keep identical indices.
    def coords(mood):
        verts = []
        for i in range(25):
            t = i/24
            u = 2*t-1
            arch = max(.0005,1-u*u)**.70
            if kind == 'eye':
                x = s*(.226 + .155*u)
                # Flat upper lid, cut-away inner corner and rounded lower lid.
                top = 3.738 + (.020 if s>0 else .010)*u + .014*s
                top += .011*arch - .003*(1-u)**2
                bottom = top - (.110 if s>0 else .094)*arch
                if mood == 'Angry':
                    top = 3.707 + .069*u
                    bottom = top - .067*arch
                elif mood == 'Surprise':
                    top = 3.698+.109*arch
                    bottom = 3.698-.117*arch
                elif mood in ('Happy','Wink','Blink','Sad'):
                    base,tilt,bow,width = {
                        'Happy':(3.666,.014,.071,.033),
                        'Blink':(3.683,.008,-.018,.015),
                        'Wink':(3.673,.006,.039,.022),
                        'Sad':(3.668,-.052,.013,.073)}[mood]
                    top = base + tilt*u + bow*arch
                    bottom = top-width*arch
                z = (top+bottom)/2
                half = (top-bottom)/2 + .001
            else:
                radius, rise, curve, gap, skew = {
                    'Happy': (.162,.024,-.046,.058,.006), 'Angry':(.118,-.018,.026,.008,0),
                    'Surprise':(.063,-.02,0,.07,0), 'Sad':(.09,-.026,.045,.01,-.008),
                    'Talk':(.115,-.012,-.01,.058,0), 'Wink':(.126,.006,-.045,.024,.037)
                }.get(mood,(.086,.004,-.006,.006,.012))
                x = radius*u + .027
                z = 3.513 + rise + curve*arch + skew*u
                half = gap*arch+.001
                if kind == 'inside':
                    x = .027 + radius*u*.865
                    half = max(.0002,(gap-.015)*arch)
                    if gap < .015:
                        z = 3.51
            for j in range(5):
                height = z + half*(j/2-1)
                distance = offset
                if kind == 'inside' and gap < .015:
                    distance = -.035
                verts.append((x, face_y(x,height,distance),height))
        return verts
    faces = []
    for i in range(24):
        for j in range(4):
            a = 5*i+j
            f = (a,a+5,a+6,a+1)
            faces.append(f if s>0 else f[::-1])
    obj = build(label, coords('Base'), faces, material, 'Head')
    obj.shape_key_add(name='Basis')
    for mood in ['Happy','Angry','Surprise','Sad','Wink','Blink','Talk']:
        if mood == 'Wink' and s>0 and kind in ('eye',):
            continue
        if mood=='Blink' and kind!='eye' or mood=='Talk' and kind not in ('mouth','inside'):
            continue
        key = obj.shape_key_add(name=mood)
        for p, xyz in zip(key.data,coords(mood)):
            p.co = xyz


def features():
    for s, suffix in sides:
        expression_panel('Eye'+suffix, s, 'eye',cream,.017)
    expression_panel('Smile',1,'mouth',cream,.019)
    expression_panel('Mouth cavity',1,'inside',ink,.025)


def fit_hem():
    """Lift the side of the sweatshirt over the knee on the high step."""
    for obj, tag in parts.items():
        if tag != 'Body' or min(p.co.z for p in obj.data.vertices) > 2.36:
            continue
        obj.shape_key_add(name='Basis')
        key = obj.shape_key_add(name='Lift hem')
        for point in key.data:
            x, y, z = point.co
            low = max(0., min(1., (2.34-z)/.61))
            front = max(0., min(1.,(.14-y)/.34))
            left = max(0., min(1.,(x+.07)/.32))
            amount = low * front * left*left*(3-2*left)
            point.co.z += .235*amount
            point.co.y -= .068*amount


def hoodie():
    rows = [(1.718,.388,.281),(1.746,.443,.326),(1.837,.467,.346),
            (1.967,.49,.359),(2.12,.499,.365),(2.31,.49,.358),
            (2.56,.475,.349),(2.76,.476,.338),(2.94,.49,.314),
            (3.022,.428,.281),(3.066,.295,.234),(3.087,.182,.18)]
    loft('Fleece pullover',rows,fleece,'Body',.021,2,exponent=.76)
    loft('Elastic waist',[(1.711,.398,.296),(1.722,.433,.319),(1.785,.465,.343),
         (1.854,.467,.35)],fold,'Body',.008,exponent=.76)
    # Folded hood drapes down the back. The cowl tapers to an overlapping lapel.
    loft('Draped hood',[(2.44,.076,.055,0,.34),(2.48,.23,.109,0,.354),
         (2.62,.339,.151,0,.345),(2.88,.405,.214,0,.298),
         (3.073,.399,.246,0,.257),(3.172,.346,.206,0,.234),
         (3.222,.209,.152,0,.211)],fleece,'Body',.014,2)
    loft('Cowl',[(2.829,.116,.23,0,-.118),(2.954,.254,.343,0,-.042),
         (3.06,.351,.36),(3.153,.319,.295),(3.192,.245,.222),
         (3.171,.163,.154)],fleece,'Body',.012,2)
    line('Collar fold',[(.26,-.201,3.128),(.225,-.297,3.079),(.158,-.36,3.021),
         (.071,-.387,2.922),(.024,-.363,2.90)],.014,seam,'Body')
    for s, suffix in sides:
        x = .103*s
        tip = 2.476+.041*s
        line('Hood cord'+suffix,[(x,-.385,2.944),(x,-.396,2.904),
             (x*1.03,-.382,2.759),(x*1.20,-.386,tip+.091),
             (x*1.27,-.399,tip)],.020,cream,'Body')
        sweep('Dipped tip'+suffix,[(x*1.28,-.4,tip-.032,.022),
              (x*1.26,-.399,tip+.025,.023),(x*1.25,-.397,tip+.04,.022)],
              saffron,'Body')
    def stitch(x,z):
        return (x, -.375 + .42*abs(x)**2 + .20*max(0,2-z),z)
    # Asymmetric patch pocket with one angled opening and a woven tab.
    path = [(-.337,1.89),(-.333,1.929),(-.256,2.09),(-.22,2.144),
            (-.171,2.165),(.051,2.201),(.223,2.231),(.248,2.222),
            (.315,2.024),(.332,1.907),(.334,1.884)]
    line('Pocket seam', [stitch(x,z) for x,z in path],.014,seam,'Body')
    line('Pocket tab', [stitch(x,z) for x,z in [(.252,2.196),(.264,2.161),
         (.276,2.121)]],.018,saffron,'Body')


def limbs():
    for s, suffix in sides:
        a = 'Arm'+suffix
        l = 'Leg'+suffix
        # Loops pack closely around each flexion zone.
        arm_rows = [(1.745,.82,-.151,.129),(1.832,.803,-.126,.151),(1.96,.777,-.071,.163),
                    (2.185,.722,.023,.162),(2.251,.704,.047,.166),(2.314,.69,.065,.158),
                    (2.382,.67,.058,.168),(2.56,.611,.036,.172),(2.82,.529,0,.193),
                    (2.94,.495,0,.189),(3.045,.493,0,.132),(3.075,.49,0,.045)]
        loft('Sleeve'+suffix,[(z,r,r,s*x,y) for z,x,y,r in arm_rows],fleece,a,.015,2,24)
        loft('Rib cuff'+suffix,[(1.705,.126,.123,s*.83,-.166),
             (1.724,.138,.137,s*.825,-.158),(1.81,.151,.152,s*.805,-.128),
             (1.834,.15,.151,s*.803,-.124)],fold,a,.007,1,24)
        for z,x,y in [(2.215,.716,.032),(2.269,.703,.053)]:
            line('Elbow tuck'+suffix,[(s*(x+u),y-.162+u*u*2.8,z-.18*u)
                 for u in (-.079,-.055,.011,.061)],.009,seam,a)
        leg_rows = [(.16,.345,0,.104),(.33,.34,-.01,.098),(.75,.324,-.055,.105),
                    (.97,.316,-.079,.112),(1.045,.314,-.085,.111),(1.12,.311,-.078,.115),
                    (1.46,.301,-.047,.118),(1.85,.285,0,.13),(2.0,.285,0,.122)]
        loft('Joggers'+suffix,[(z,r,r,s*x,y) for z,x,y,r in leg_rows],night,l,.016,1,20)
        line('Leg piping'+suffix,[(s*(x+.86*r),y-.54*r,z) for z,x,y,r in leg_rows],
             .009,tracing,l)
        shoe(s,suffix)
        hand(s,suffix)


def shoe(s, suffix):
    bone = 'Foot'+suffix
    def sole(name, rows, material, width):
        loft(name+suffix,[(z,w,d,s*.345,y) for z,w,d,y in rows],material,bone,width,1,32,.76)
    sole('Sole',[(.014,.142,.302,-.139),(.019,.164,.334,-.139),(.064,.17,.341,-.139),
         (.088,.166,.336,-.139)],night,.009)
    sole('Sneaker',[(.071,.167,.334,-.139),(.104,.176,.34,-.14),(.155,.17,.323,-.14),
         (.212,.155,.226,-.064),(.26,.129,.148,-.003),(.29,.13,.135,0)], white,.014)
    sole('Heel counter',[(.168,.142,.135,.037),(.24,.146,.145,.03),(.308,.135,.136,.015)],night,.009)
    sole('Ankle binding',[(.274,.138,.138,.01),(.315,.142,.136,.01),(.336,.116,.124,.01)],night,.006)
    for k in range(3):
        y = -.155-.062*k
        z = .265-.025*k
        line('Lace'+suffix,[(s*.345+dx,y,z-abs(dx)*.23) for dx in (-.093,0,.093)],.012,tracing,bone)
    line('Toe flash'+suffix,[(s*.345+dx,-.475+.82*dx*dx,.114) for dx in (-.055,0,.055)],.016,knit,bone)


def hand(s,suffix):
    loft('Palm'+suffix,[(1.518,.098,.042,s*.848,-.191),(1.546,.123,.064,s*.848,-.186),
         (1.625,.127,.079,s*.843,-.18),(1.692,.094,.069,s*.833,-.167),
         (1.767,.082,.066,s*.822,-.154)],skin,'Hand'+suffix,.009,1,24,.8)
    for i,(dx,length) in enumerate(zip([-.088,-.029,.03,.089],[.211,.238,.218,.171])):
        pts = []
        for t, r in [(-.08,.025),(0,.031),(.12,.033),(.35,.032),(.47,.031),(.55,.031),
                     (.7,.03),(.76,.03),(.86,.029),(.96,.023),(1,.009)]:
            pts.append((s*(.847+dx*(1+.29*t)), -.19-.056*t*t,1.55-length*t,r))
        sweep('Digit '+str(i+1)+suffix,pts,skin,'Digit'+str(i)+suffix,.0055,1,n=12)
    sweep('Thumb'+suffix,[(s*.79,-.184,1.654,.052),(s*.754,-.21,1.615,.049),
          (s*.704,-.245,1.55,.043),(s*.69,-.268,1.505,.038),(s*.687,-.27,1.48,.018)],
          skin,'Thumb'+suffix,.007,2)


head()
features()
hoodie()
fit_hem()
limbs()
# Scale all local facial coordinates around the base of the jaw.
for part, target in parts.items():
    if target == 'Head':
        part.scale = (.810, .810, .810)
        part.location.z = 3.22 * (1-.810)
bpy.context.view_layer.update()
from rig import bind, check
from motion import animate, gallery, test_frames, validate

rig = bind(parts)
check(rig)
if '--gallery' in sys.argv:
    gallery(rig)
animate(rig)
validate(rig)
if '--test' in sys.argv:
    test_frames()
else:
    layout()
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Iskra.blend'),compress=True)
