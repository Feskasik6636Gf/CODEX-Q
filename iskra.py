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
teal = cel('Iris fleece', '382877', '6149CD', '7058DA', 'F3AF74')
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
light = cel('Lavender', '513996', '886AE3', '9276EC', 'F8AE72')
amber = saffron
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
             (4.537,.213,.22,.191,.185),(4.570,.149,.161,.28,.20),
             (4.577,.092,.10,.314,.224),(4.566,.041,.05,.337,.236)]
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
                top = 3.738 + (.033 if s>0 else .020)*u + .014*s
                top += .011*arch - .010*(1-u)**2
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
        if mood == 'Wink' and s>0 and kind in ('eye','brow'):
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


def jacket():
    sections = [(1.727,.395,.289),(1.751,.436,.319),(1.84,.461,.333),
                (2.05,.465,.348),(2.43,.446,.337),(2.74,.45,.338),
                (2.92,.476,.312),(3.007,.423,.285),(3.066,.295,.234),(3.087,.182,.18)]
    loft('Track jacket',sections,teal,'Body',.02,2,exponent=.79)
    loft('Elastic waist',[(1.713,.393,.302),(1.727,.441,.32),(1.80,.45,.335),
         (1.843,.45,.334)],night,'Body',.012,exponent=.79)
    loft('Stand collar',[(2.99,.232,.226),(3.049,.302,.265),(3.201,.286,.254),
         (3.228,.26,.236)],night,'Body',.014,exponent=.8)
    loft('Collar piping',[(3.17,.294,.26),(3.19,.295,.26),(3.208,.283,.252)],
         amber,'Body',.002,exponent=.8)
    zip_path = [(0,-.333,1.77),(0,-.346,1.88),(0,-.36,2.13),(0,-.343,2.54),
                (0,-.345,2.75),(0,-.318,2.93),(0,-.26,3.045),(0,-.274,3.131)]
    line('Zipper tape',zip_path,.029,seam,'Body')
    line('Zipper',[(x,y-.022,z) for x,y,z in zip_path],.009,light,'Body')
    loft('Zip pull',[(2.93,.036,.017,0,-.363),(2.942,.042,.023,0,-.36),
         (3.043,.025,.021,0,-.306),(3.076,.026,.017,0,-.276)],amber,'Body',.007,1,12,.65)
    for s, suffix in sides:
        for mat, r, dy in [(seam,.022,0),(light,.007,-.019)]:
            line('Slant pocket'+suffix,[(s*.211,-.342+dy,1.932),(s*.276,-.314+dy,2.054),
                 (s*.368,-.259+dy,2.217)],r,mat,'Body')
    # Lightning emblem on the left breast.
    points = [(.23,2.86),(.128,2.671),(.211,2.68),(.157,2.54),(.331,2.752),(.24,2.735),(.303,2.86)]
    for back in (False, True):
        coords = [(x*(-1 if back else 1), (.357-.44*x*x)*(1 if back else -1),z) for x,z in points]
        build('Spark emblem',coords,[tuple(range(len(coords)))],amber,'Body')


def limbs():
    for s, suffix in sides:
        a = 'Arm'+suffix
        l = 'Leg'+suffix
        # Loops pack closely around each flexion zone.
        arm_rows = [(1.745,.82,-.151,.128),(1.825,.803,-.126,.148),(2.07,.75,-.022,.15),
                    (2.245,.707,.043,.143),(2.31,.69,.065,.14),(2.368,.674,.055,.153),
                    (2.56,.611,.036,.162),(2.82,.529,0,.181),(2.94,.495,0,.172),
                    (3.008,.493,0,.129),(3.043,.49,0,.05)]
        loft('Sleeve'+suffix,[(z,r,r,s*x,y) for z,x,y,r in arm_rows],teal,a,.014,2,24)
        for name,mat,profiles in [
            ('Cuff',night,[(1.71,.829,-.165,.129),(1.728,.825,-.158,.135),(1.83,.801,-.12,.149),(1.86,.795,-.112,.151)]),
            ('Wrist tape',amber,[(1.747,.821,-.151,.145),(1.752,.820,-.150,.148),
             (1.793,.811,-.133,.154),(1.797,.810,-.132,.152)]),
            ('Racing band',white,[(2.515,.63,.038,.17),(2.535,.622,.037,.171),(2.63,.593,.026,.178),(2.65,.585,.023,.179)]),
            ('Band edge',night,[(2.465,.646,.046,.166),(2.492,.638,.042,.17)])]:
            loft(name+suffix,[(z,r,r,s*x,y) for z,x,y,r in profiles],mat,a,.003,1,24)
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
    sole('Heel counter',[(.168,.142,.135,.037),(.24,.146,.145,.03),(.308,.135,.136,.015)],teal,.009)
    sole('Ankle binding',[(.274,.138,.138,.01),(.315,.142,.136,.01),(.336,.116,.124,.01)],night,.006)
    for k in range(3):
        y = -.155-.062*k
        z = .265-.025*k
        line('Lace'+suffix,[(s*.345+dx,y,z-abs(dx)*.23) for dx in (-.093,0,.093)],.017,amber,bone)
    line('Toe flash'+suffix,[(s*.345+dx,-.475+.82*dx*dx,.114) for dx in (-.055,0,.055)],.016,teal,bone)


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
jacket()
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
