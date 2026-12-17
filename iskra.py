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
from studio import cel, flat, outline, scene, still, view

skin = cel('Dusk', '221A33', '39304A', '483C58', 'BB9295')
night = cel('Midnight twill', '18162C', '282840', '343553', 'AC91A9')
teal = cel('Lagoon', '07536A', '009D99', '21C3AC', 'FFE39C')
light = cel('Sea glass', '1B958A', '45E0BD', '8CF6D6', 'FFF3B5')
hair = cel('Paprika', '902643', 'E34B32', 'FF803B', 'FFE28B')
copper = cel('Apricot', 'B92D34', 'F6682D', 'FF9C45', 'FFF1A8')
root = cel('Mulberry', '401C3B', '72253D', 'A43440', 'FC9771')
white = cel('Canvas', 'B2ACC9', 'FFF0D7', 'FFFBE7', 'FFFBE0')
amber = cel('Saffron', 'CE5631', 'FFAB29', 'FFDA56', 'FFF1A3')
seam = flat('Deep seam', '10394B')
ink = flat('Graphic ink', '160F29')
gold = flat('Luminous honey', 'FFDE79')
cream = flat('Vanilla', 'FFF4D3')
rose = flat('Rose', 'FF8463')
glint = flat('Hair glint', 'FFBB58')
tracing = flat('Reflected light', '77627C')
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
        shell.thickness = width*1.33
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
    # The back hairline dips at the nape and rises above the forehead.
    sections = []
    for k in range(14):
        sec = []
        for j in range(48):
            t = j*2*pi/48
            base = -.21 + .59*cos(t)
            a = base + (1.54-base)*k/13
            sec.append((.623*cos(a)*sin(t), .022-.598*cos(a)*cos(t), 3.81+.62*sin(a)))
        sections.append(sec)
    rings('Undercut', sections, root, 'Head', .014, 1, False)
    # Hand-specified swept locks wrap the crown. Tips are biased to one side.
    locks = [
        (root, [(-.5,.14,3.86,.12,.12),(-.5,.17,4.23,.17,.22),(-.31,.18,4.46,.2,.26),
                (-.08,.16,4.54,.14,.18),(.07,.17,4.7,.008,.01)]),
        (hair, [(.4,.15,3.99,.15,.1),(.48,.16,4.24,.22,.23),(.33,.2,4.44,.2,.29),
                (.12,.22,4.51,.11,.18),(.03,.23,4.64,.008,.01)]),
        (hair, [(-.41,-.27,3.88,.04,.065),(-.55,-.24,4.05,.13,.16),
                (-.58,-.16,4.25,.105,.16),(-.7,-.1,4.39,.006,.008)]),
        (copper, [(-.5,-.18,4.1,.079,.08),(-.4,-.22,4.36,.167,.21),
                  (-.1,-.19,4.51,.202,.25),(.21,-.1,4.56,.144,.205),(.44,-.03,4.77,.005,.009)]),
        (hair, [(.45,-.16,3.82,.014,.01),(.57,-.18,4.07,.151,.218),(.56,-.15,4.3,.152,.182),
                (.68,-.12,4.47,.008,.01)]),
        (hair, [(-.49,-.28,4.13,.09,.11),(-.26,-.41,4.31,.201,.201),
                (.09,-.4,4.34,.253,.23),(.40,-.27,4.35,.198,.24),
                (.61,-.16,4.46,.117,.19),(.72,-.1,4.63,.005,.01)]),
        (copper, [(-.42,-.34,4.12,.095,.13),(-.22,-.5,4.22,.158,.135),
                  (.10,-.49,4.22,.165,.15),(.38,-.42,4.24,.126,.14),(.58,-.32,4.38,.006,.007)]),
        (hair, [(-.53,-.24,4.16,.07,.069),(-.39,-.44,4.14,.124,.133),
                (-.12,-.53,4.11,.104,.11),(.18,-.54,4.17,.005,.01)])]
    for i, (mat, path) in enumerate(locks):
        sweep(f'Quiff {i+1}', path, mat, 'Head', .011, 2, n=16)
    sweep('Brush reflection', [(-.31,-.539,4.22,.003),(-.22,-.606,4.26,.023),
          (-.13,-.622,4.274,.023),(.04,-.61,4.28,.001)], glint, 'Head')
    for s, suffix in sides:
        def pad(label, rows, mat, width):
            return sweep(label+suffix, [(s*x,-.015,3.765,r,r) for x,r in rows],
                         mat, 'Head', width, 1, n=32)
        pad('Ear cushion', [(.51,.16),(.54,.213),(.62,.22),(.66,.203)], night, .016)
        pad('Receiver', [(.63,.18),(.66,.19),(.715,.175),(.723,.154)], teal, .011)
        pad('Dial', [(.716,.127),(.73,.132),(.745,.11)], night, .007)
        line('Pulse'+suffix, [(s*.755,-.08,3.738),(s*.755,-.037,3.817),
             (s*.755,-.01,3.705),(s*.755,.045,3.783)], gold_radius, gold, 'Head', (1,0,0))


gold_radius = .021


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
                x = s*(.238 + .148*u)
                slope, lift, opening, curve = {
                    'Happy': (.008, .016, .020, .063), 'Angry': (.083, -.03, .046, -.014),
                    'Surprise': (.002,.035,.126,.002), 'Sad': (-.046,-.016,.045,-.022),
                    'Blink': (.002,0,.010,-.02), 'Wink': (.0,.014,.012,.037)
                }.get(mood,(.038 if s>0 else .022, .01 if s>0 else 0, .066, -.016))
                z = 3.752 + lift + slope*u + curve*arch
                half = opening*arch + .001
            elif kind == 'brow':
                x = s*(.234+.149*u)
                tilt, raise_by = {'Happy':(.015,.023),'Sad':(-.065,.048),
                                  'Angry':(.095,-.039),'Surprise':(0,.066)}.get(mood,(.032,.024*s))
                z = 3.875 + tilt*u + .027*arch + raise_by
                half = .017*arch+.002
            else:
                radius, rise, curve, gap, skew = {
                    'Happy': (.162,.024,-.046,.058,.006), 'Angry':(.118,-.018,.026,.008,0),
                    'Surprise':(.063,-.02,0,.07,0), 'Sad':(.09,-.026,.045,.01,-.008),
                    'Talk':(.115,-.012,-.01,.058,0), 'Wink':(.126,.006,-.045,.024,.037)
                }.get(mood,(.109,.006,-.023,.008,.027))
                x = radius*u + .021
                z = 3.534 + rise + curve*arch + skew*u
                half = gap*arch+.001
                if kind == 'inside':
                    x = .021 + radius*u*.865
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
        expression_panel('Eye'+suffix, s, 'eye',gold,.013)
        expression_panel('Brow'+suffix, s, 'brow',cream,.014)
    expression_panel('Smile',1,'mouth',cream,.019)
    expression_panel('Mouth cavity',1,'inside',ink,.025)
    for i in range(2):
        x = .31 + i*.059
        z = 3.602 + i*.017
        line('Cheek dash', [(a,face_y(a,b,.012),b) for a,b in
             [(x-.012,z-.022),(x,z),(x+.012,z+.022)]], .011, rose, 'Head')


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
            ('Wrist tape',amber,[(1.754,.822,-.148,.138),(1.786,.815,-.139,.144),(1.81,.811,-.132,.148)]),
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
    loft('Palm'+suffix,[(1.493,.09,.054,s*.848,-.19),(1.53,.121,.068,s*.848,-.186),
         (1.625,.127,.079,s*.843,-.18),(1.692,.094,.069,s*.833,-.167),
         (1.767,.082,.066,s*.822,-.154)],skin,'Hand'+suffix,.009,1,24,.8)
    for i,(dx,length) in enumerate(zip([-.088,-.029,.03,.089],[.211,.238,.218,.171])):
        pts = []
        for t, r in [(0,.030),(.12,.033),(.35,.032),(.47,.031),(.55,.031),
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
        part.scale = (.842, .842, .842)
        part.location.z = 3.22 * (1-.842)
bpy.context.view_layer.update()
from rig import bind, check, control, curl, expression
rig = bind(parts)
check(rig)
view(25)
scene.cycles.samples = 14
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Iskra.blend'),compress=True)
control(rig,'Pelvis',(0,0,1.84))
control(rig,'Wrist IK.L',(1.14,-.39,3.16),(0,-168,0))
control(rig,'Elbow pole.L',(1.55,.15,1.53))
control(rig,'Wrist IK.R',(-.81,-.34,1.84))
control(rig,'Ankle IK.R',(-.38,-.37,.21))
curl(rig,'.R',.87)
expression(rig,'Happy')
check(rig)
still('rig-test',14,size=5.24,aim=(.15,0,2.23))
