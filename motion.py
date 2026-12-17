"""Five seconds at 30 fps: walk, catch the beat, spring, shuffle and salute."""
import math
from math import sin, cos, pi
from pathlib import Path

import bpy
from mathutils import Vector, Euler
from studio import scene, cam, feet, ground, view, still, flat
from rig import control, curl, expression, SIDES


def ease(t):
    t = min(1., max(0., t))
    return t*t*(3-2*t)


def sample(keys, frame):
    """Cubic Hermite curves, stopping only at reversals and held poses."""
    if frame <= keys[0][0]:
        return keys[0][1:]
    if frame >= keys[-1][0]:
        return keys[-1][1:]
    index = next(i for i, key in enumerate(keys) if key[0] > frame)
    a, b = keys[index-1], keys[index]
    span = b[0]-a[0]
    t = (frame-a[0])/span

    def tangent(i, column):
        if i == 0 or i == len(keys)-1:
            return 0.
        left, mid, right = keys[i-1:i+2]
        u = (mid[column]-left[column])/(mid[0]-left[0])
        v = (right[column]-mid[column])/(right[0]-mid[0])
        return 2*u*v/(u+v) if u*v > 0 else 0.

    return tuple(x + (y-x)*ease(t) + span*t*(1-t)*(
        (1-t)*tangent(index-1,j) - t*tangent(index,j))
        for j,(x,y) in enumerate(zip(a[1:],b[1:]), 1))


def angles(pitch, lean, twist):
    return Euler(tuple(map(math.radians,(pitch,lean,twist)))).to_matrix()


# World-space contacts. Start/end of swing, lateral and forward landing,
# toe angle, clearance, lateral arc, forward arc, trailing toe pitch.
STEPS = {
    1: [(14,25, .28,1.59, 8,.245,.07,.03,23),
        (40,49, .04,2.15,15,.175,.06,.02,19),
        (58,70, .91,2.29,23,.81,.00,.28,28),
        (86,98, .22,2.63, 7,.30,.05,-.06,31),
        (109,125,.36,3.13,15,.78,-.09,.51,22)],
    -1: [(1,14,-.18,.98,-7,.30,-.074,.03,26),
         (25,40,-.45,2.12,-16,.34,-.08,.0,28),
         (56,84,-.27,2.48,-14,.88,.21,-.54,48),
         (98,109,-.74,2.77,-23,.242,-.09,.08,23),
         (125,136,-.51,3.43,-12,.22,-.02,.05,21)]
}


def foot_pose(s, frame):
    x, forward, yaw = (.22,.29,7) if s > 0 else (-.25,-.41,-9)
    lift = pitch = 0.
    planted = True
    for start, end, tx, dest, turn, height, arc, sweep, toe in STEPS[s]:
        if frame <= start:
            break
        if frame >= end:
            x, forward, yaw = tx, dest, turn
            continue
        planted = False
        t = (frame-start)/(end-start)
        # The rear foot tucks early and hangs for the landing on the other leg.
        time = t
        if start == 56:
            time = sample([(0,0),(.30,.43),(.64,.72),(1,1)],t)[0]
        blend = ease(time)
        arch = sin(pi*time)**2
        x += (tx-x)*blend + arc*arch
        forward += (dest-forward)*blend + sweep*arch
        yaw += (turn-yaw)*blend
        lift = height*arch
        if start == 58:
            lift += .108*sin(pi*time)
        pitch = sample([(0,0),(.29,toe),(.52,.54*toe),(.79,-13),(1,0)],time)[0]
        if start == 109:
            pitch = sample([(0,0),(.26,18),(.65,-26),(.85,-12),(1,0)],t)[0]
        break
    # Pivot about the toe on departure and the heel on arrival.
    pivot = -.441 if pitch > 0 else .163
    angle = math.radians(pitch)
    rise = .196*(cos(angle)-1) - pivot*sin(angle)
    return Vector((x,-forward,.203+rise+lift)), (pitch,0,yaw), planted


# Frame, lateral shift, distance down the track, height, pelvis roll and turn.
HIPS = [
    (1,0,-.05,1.81,-3,-9), (4,.09,.09,1.735,-4,-5), (9,.17,.34,1.88,-4,4),
    (14,.005,.63,1.79,2,9), (17,-.09,.8,1.73,5,6), (21,-.12,1.05,1.89,3,-2),
    (25,.04,1.29,1.79,-1,-10), (28,.15,1.42,1.72,-5,-7),
    (34,.22,1.73,1.89,-4,3), (40,-.09,1.87,1.76,3,13),
    (44,-.32,2.02,1.68,6,9), (49,-.35,2.13,1.814,3,-3),
    (54,-.30,2.14,1.45,3,-15), (58,-.075,2.17,1.90,-3,-10),
    (70,.58,2.26,1.85,-4,14), (74,.76,2.29,1.47,-7,11),
    (80,.60,2.31,1.81,-4,3), (84,.31,2.34,1.73,1,-8),
    (88,.06,2.40,1.60,5,-12), (94,-.18,2.47,1.86,5,-5),
    (99,-.04,2.55,1.68,-4,7), (104,.045,2.59,1.84,-5,13),
    (109,-.32,2.69,1.73,1,5), (112,-.525,2.75,1.59,6,-4),
    (118,-.59,2.79,1.87,3,-16), (125,-.14,2.95,1.73,-2,-11),
    (129,.085,3.12,1.60,-6,-4), (135,.00,3.25,1.815,-4,9),
    (140,-.197,3.32,1.715,4,12), (146,-.25,3.33,1.804,6,7),
    (150,-.24,3.33,1.79,5,8)
]

# Relative to the stage. The rib cage moves counter to the pelvis.
CHEST = [
    (1,7,4,14), (6,11,8,10), (14,3,-4,-15), (19,10,-9,-11),
    (25,4,6,17), (30,9,10,12), (35,-4,3,-6), (41,2,-10,-13),
    (45,11,-14,1), (49,-2,-7,13), (54,27,-14,27), (57,15,0,18),
    (62,-10,17,-11), (66,-7,21,-22), (70,6,16,-26),
    (75,26,15,-12), (80,6,4,19), (85,1,-13,29), (89,12,-22,20),
    (94,-6,-13,0), (99,12,9,-21), (104,1,15,-15),
    (110,17,-13,7), (113,21,-19,22), (118,-12,-12,22),
    (123,-6,6,11), (128,18,15,-11), (133,0,2,-18),
    (138,-6,-12,-11), (144,1,-6,-4), (150,-2,-8,-6)
]

# Gaze anticipates each new direction, then overshoots as the shoulders catch up.
GAZE = [
    (1,-1,-5,9), (5,8,4,6), (12,-4,6,19), (17,6,1,27),
    (23,-3,-6,36), (28,5,-3,31), (33,-7,10,4), (39,1,14,-8),
    (44,14,5,-5), (49,-4,-9,17), (53,19,-14,8), (56,6,-5,-11),
    (62,-11,1,-18), (67,-2,13,0), (73,15,20,-8),
    (77,6,3,-30), (82,-10,-12,-33), (87,4,-18,-6),
    (92,-8,0,12), (98,6,14,-4), (103,-5,8,-19),
    (110,14,-11,-10), (116,-6,-15,1), (121,-3,11,9),
    (127,18,14,0), (133,-5,-6,-24), (138,1,-15,-25),
    (143,-3,-8,-19), (150,0,-10,-22)
]


def body_pose(rig, frame):
    x, distance, z, roll, turn = sample(HIPS,frame)
    if 58 < frame < 70:
        t = (frame-58)/12
        z = 1.9-.05*t + 4*.44*t*(1-t)
        x = -.075+.655*t
    root = Vector((x,-distance,z))
    pelvis = angles(0,roll,turn)
    chest = angles(*sample(CHEST,frame))
    gaze = angles(*sample(GAZE,frame))
    neck = chest.to_quaternion().slerp(gaze.to_quaternion(),.33).to_matrix()
    control(rig,'Pelvis',root,pelvis,frame)
    control(rig,'Body',rotation=pelvis.transposed() @ chest,frame=frame)
    control(rig,'Neck',rotation=chest.transposed() @ neck,frame=frame)
    control(rig,'Head',rotation=neck.transposed() @ gaze,frame=frame)
    return root, root + pelvis @ Vector((0,0,.17)), chest


def legs(rig, frame, root):
    for (s, side), shadow in zip(SIDES,feet):
        ankle, rotation, _ = foot_pose(s,frame)
        control(rig,'Ankle IK'+side,ankle,rotation,frame)
        knee = ankle.lerp(root,.35) + Vector((s*.32,-1.35,0))
        control(rig,'Knee pole'+side,knee,frame=frame)
        shadow.location = (ankle.x,ankle.y-.134,-.004)
        height = max(0,ankle.z-.203)
        shadow.scale = (1+.5*height,1+.24*height,1.)
        opacity = shadow.data.materials[0].node_tree.nodes.get('Map Range').inputs[3]
        opacity.default_value = .73/(1+5*height)
        opacity.keyframe_insert(data_path='default_value',frame=frame)
        shadow.keyframe_insert(data_path='location',frame=frame)
        shadow.keyframe_insert(data_path='scale',frame=frame)
    ground.location = (root.x,root.y+.06,-.012)
    ground.keyframe_insert(data_path='location',frame=frame)

# Hand paths in the shoulder frame: outward, forward, up, swing from vertical,
# wrist pitch, palm turn, grip. Accents trail the arm by a few frames.
LEFT = [
    (1,.27,-.42,-1.09,-5,23,30,.45), (9,.19,.26,-1.12,8,-10,25,.26),
    (15,.02,.82,-.76,16,-47,34,.49), (21,.28,.14,-1.14,7,-17,20,.34),
    (26,.36,-.46,-1.01,4,19,27,.30), (30,.69,.09,-.72,34,-14,26,.18),
    (34,.61,.46,-.04,119,-14,14,.055), (38,.34,.20,.35,191,4,0,.11),
    (45,.30,.22,.34,191,0,0,.13), (48,.53,.52,.20,151,-5,8,.28),
    (55,-.40,.80,-.69,-5,-48,11,.84), (57,-.18,.87,-.36,47,-52,2,.72),
    (61,.69,.54,.51,111,8,0,.16), (64,1.00,.18,.77,133,3,0,.0),
    (67,1.04,.12,.71,128,4,-5,.0), (70,1.12,.10,.27,108,5,9,.08),
    (74,.94,.34,-.54,67,-6,19,.29), (77,.52,.43,-.93,36,-9,32,.55), (81,-.27,.73,-.63,-28,-51,22,.74),
    (86,-.40,.65,-.24,-64,-68,45,.88), (91,.09,.13,-.89,6,-28,31,.65),
    (96,.69,-.14,-.92,31,4,13,.27), (101,.94,.39,-.15,77,-13,-2,.08),
    (105,.65,.72,-.06,106,-18,-8,.03), (111,-.48,.65,-.64,-52,-37,20,.88),
    (117,.84,-.26,-.76,42,17,23,.48), (122,.96,-.12,-.60,51,15,19,.21),
    (128,.29,.51,-.91,19,-21,5,.58), (133,.73,.55,.04,98,-23,6,.11),
    (137,.52,.32,.54,169,6,8,.57), (142,.40,.39,.46,183,3,11,.63),
    (146,.47,.36,.50,167,0,3,.61), (150,.44,.37,.48,171,3,5,.61)
]
RIGHT = [
    (1,.05,.85,-.72,17,-47,31,.52), (9,.25,.01,-1.14,2,-17,19,.28),
    (15,.29,-.49,-1.05,-5,21,37,.45), (20,.16,.26,-1.14,8,-11,36,.33),
    (26,-.02,.84,-.67,8,-45,35,.53), (32,.43,.23,-.98,21,-22,26,.23),
    (39,.35,-.36,-1.03,10,20,17,.22), (44,.26,.14,-1.11,16,-7,24,.19),
    (48,-.05,.63,-.76,-5,-44,29,.42), (55,.71,-.66,-.74,27,29,24,.46),
    (61,1.06,-.38,-.44,51,29,0,.20), (65,1.15,.10,-.40,70,-3,0,.06),
    (71,.62,.44,-.74,30,-37,31,.36), (75,-.33,.85,-.15,-48,-52,29,.83),
    (79,-.47,.64,-.13,-37,-67,16,.82), (83,.43,.78,.16,59,-54,11,.37),
    (87,1.14,.22,.43,113,-2,0,.82), (91,1.17,.20,.35,110,3,0,.88),
    (94,.95,.47,.19,99,0,20,.52), (97,.79,.56,-.47,66,-8,22,.25),
    (101,.33,.24,-1.05,32,5,25,.17),
    (105,-.10,.82,-.68,-7,-47,22,.47), (111,.09,.72,-.44,27,-57,34,.92),
    (117,.74,.70,.44,155,-18,18,.86), (121,.72,.72,.18,137,-25,13,.74),
    (125,.89,.41,-.57,82,-12,18,.33), (129,.49,-.24,-.98,41,17,18,.22), (135,.16,-.12,-.96,8,9,37,.32),
    (140,.04,.21,-.75,-25,-4,40,.44), (146,.015,.23,-.69,-21,-9,44,.32),
    (150,.022,.22,-.70,-22,-8,44,.34)
]


def wrist_rotation(bones, side, origin, wrist, pole, pose):
    """Ease the wrist toward the solved forearm as the bend grows."""
    upper = bones['Upper arm'+side].length
    lower = bones['Forearm'+side].length
    axis = (wrist-origin).normalized()
    reach = (wrist-origin).length
    along = (reach*reach + upper*upper - lower*lower)/(2*reach)
    radius = math.sqrt(max(0., upper*upper - along*along))
    bend = pole-origin
    bend = (bend-axis*axis.dot(bend)).normalized()
    elbow = origin + along*axis + radius*bend
    forearm = (wrist-elbow).normalized()
    rest = bones['Hand'+side]
    hand = pose @ (rest.tail_local-rest.head_local).normalized()
    delta = hand.rotation_difference(forearm)
    degrees = math.degrees(delta.angle)
    if degrees <= 26:
        return pose
    # A soft limit preserves the drag of the hand through changes of direction.
    reduction = degrees - 26 - 23*math.tanh((degrees-26)/23)
    delta.angle = math.radians(reduction)
    return delta.to_matrix() @ pose


def arms(rig, frame, base, chest):
    palms = {}
    for s,side in SIDES:
        path = LEFT if s>0 else RIGHT
        out, forward, up, swing, pitch, turn, grip = sample(path,frame)
        lift = sample(path,frame+2)[2]
        shrug = angles(0,-s*(lift+.65)*7,-s*forward*10)
        control(rig,'Clavicle'+side,rotation=shrug,frame=frame)
        mount = Vector((.12*s,0,.775)) + shrug @ Vector((.375*s,0,.04))
        origin = base + chest @ mount
        reach = Vector((out*s,-forward,up))
        wrist = origin + chest @ reach
        if s>0 and 34 < frame < 49:
            # Locate the earbud with the actual head transforms.
            gaze = angles(*sample(GAZE,frame))
            neck = chest.to_quaternion().slerp(gaze.to_quaternion(),.33)
            ear = base + chest @ Vector((0,0,.98)) + neck @ Vector((0,0,.15))
            ear += gaze @ Vector((.595,-.089,.167))
            wrist = wrist.lerp(ear, sample([(34,0),(38,1),(45,1),(49,0)],frame)[0])
        height = ease((up+1.1)/1.25)
        pole = origin + chest @ Vector((s*(.58+.5*forward),1.02-.44*height,-.30-1.12*height))
        control(rig,'Elbow pole'+side,pole,frame=frame)
        palm = wrist_rotation(rig.data.bones, side, origin, wrist, pole,
                              chest @ angles(pitch,-s*swing,s*turn))
        palms[side] = wrist, palm.to_quaternion()

        # Let the little finger follow the index. The two signs deliberately
        # isolate fingers, with a shorter release than the wrist recovery.
        point = sample([(81,0),(86,1),(93,1),(98,0)],frame)[0] if s<0 else 0.
        peace = ease((frame-132)/6) if s>0 else 0.
        fingers = []
        for digit in range(4):
            amount = sample(path,frame-.78*digit)[6]*(.80+.11*digit)
            if digit == 0:
                amount *= 1-point
            amount += peace*((0 if digit<2 else .98)-amount)
            fingers.append(amount)
        fan = (1-grip)*4 + peace*11
        curl(rig,side,grip,frame,fingers,fan)
    return palms


def ease_palms(rig, keys):
    # A symmetric five-frame filter rounds the turn but leaves IK positions
    # and the timing of the headphone contact untouched.
    for _, side in SIDES:
        for i, pair in enumerate(keys):
            wrist, q = pair[side]
            def average_around(offset):
                a = keys[max(i-offset,0)][side][1]
                b = keys[min(i+offset,len(keys)-1)][side][1]
                return a.slerp(b,.5)
            near = q.slerp(average_around(1),8/14)
            pose = near.slerp(average_around(2),2/16)
            control(rig,'Wrist IK'+side,wrist,pose.to_matrix(),i+1)


def performance(rig, frame):
    # Change expression between accents. The gaze is keyed independently.
    cues = [('Blink',[(8,0),(10,1),(13,0)]),
            ('Surprise',[(23,0),(28,.83),(31,.68),(34,0)]),
            ('Happy',[(35,0),(40,.95),(45,.85),(49,0)]),
            ('Angry',[(49,0),(54,.68),(58,0)]),
            ('Happy',[(58,0),(63,1),(69,.85),(73,0)]),
            ('Blink',[(73,0),(75,1),(77,0)]),
            ('Talk',[(81,0),(87,.80),(91,.66),(96,0)]),
            ('Blink',[(101,0),(103,1),(106,0)]),
            ('Happy',[(110,0),(118,1),(124,0)]),
            ('Blink',[(126,0),(128,1),(131,0)]),
            ('Wink',[(134,0),(139,1),(146,1),(150,0)])]
    for mood, keys in cues:
        if keys[0][0] < frame < keys[-1][0]:
            expression(rig,mood,sample(keys,frame)[0],frame)
            return
    expression(rig,frame=frame)


def stage(rig, frame):
    root, base, chest = body_pose(rig,frame)
    legs(rig,frame,root)
    palms = arms(rig,frame,base,chest)
    rig['Lift hem'] = sample([
        (56,0.), (61,.38), (64,.83), (67,.55), (71,0.),
        (108,0.), (113,.38), (117,1.), (121,.59), (126,0.)],frame)[0]
    rig.keyframe_insert(data_path='["Lift hem"]',frame=frame)
    performance(rig,frame)
    # A smooth follow leaves room in the direction of travel. No following
    # of the vertical bounce: the audience needs to see the height change.
    angle, x, travel, z, size = sample([
        (1,34,0,.08,2.2,5.26), (26,17,0,1.31,2.21,5.16),
        (46,5,-.17,2.06,2.19,5.05), (64,-3,.29,2.2,2.43,5.99),
        (76,-6,.44,2.34,2.26,5.49), (93,-9,-.08,2.44,2.21,5.38),
        (114,-19,-.25,2.81,2.18,5.35), (135,-23,-.09,3.25,2.19,5.01),
        (150,-21,-.13,3.34,2.19,4.99)],frame)
    view(angle,(x,-travel,z),size,7,(800,960))
    cam.keyframe_insert(data_path='location',frame=frame)
    cam.keyframe_insert(data_path='rotation_euler',frame=frame)
    cam.data.keyframe_insert(data_path='ortho_scale',frame=frame)
    return palms


def track():
    from evening import rooftop
    rooftop()
    paint = flat('Track • pearl','EEE5DA')
    accent = flat('Track • lavender','ABA5C9')
    for s,_ in SIDES:
        for i in range(-15,7):
            x, y = 1.22*s, i*.84
            width = .13 if i%4==0 else .056
            mesh = bpy.data.meshes.new('Inlay')
            mesh.from_pydata([(x-width,y-.14,-.022),(x+width,y-.14,-.022),
                              (x+width,y+.14,-.022),(x-width,y+.14,-.022)],[],[(0,1,2,3)])
            mesh.materials.append(accent if i%4==0 else paint)
            obj = bpy.data.objects.new('Track mark',mesh)
            scene.collection.objects.link(obj)


KEY_POSES = [1, 8, 14, 20, 26, 31, 35, 40, 45, 49, 54, 58, 61, 64, 67,
             70, 74, 79, 83, 88, 93, 99, 104, 111, 117, 122, 128, 134, 141, 150]


def animate(rig):
    scene.frame_start, scene.frame_end = 1, 150
    for frame, name in [(1,'Strut'), (28,'Listen'), (40,'Earbud'), (54,'Coil'),
                        (64,'Leap'), (74,'Absorb'), (88,'Point'), (99,'Shuffle'),
                        (117,'Knee lift'), (128,'Settle'), (141,'Peace')]:
        scene.timeline_markers.new(name,frame=frame)
    palms = [stage(rig,frame) for frame in range(1,151)]
    ease_palms(rig,palms)
    track()
    scene.cycles.samples = 10
    scene.render.filepath = '//walk/'
    scene.frame_set(64)


def validate(rig):
    bones = rig.pose.bones
    errors = {'Shin':0.,'Forearm':0.}
    last_rotation = {}
    max_turn = max_bend = 0.
    planted = {}
    previous = {}
    drift = 0.
    min_sole = 1.
    slip = 0.
    for frame in range(1,151):
        scene.frame_set(frame)
        for s, side in SIDES:
            for bone, target in [('Shin','Ankle IK'),('Forearm','Wrist IK')]:
                end = bones[bone+side]
                goal = bones[target+side]
                error = (end.tail-goal.head).length
                if error > .001:
                    print('Reach',frame,bone,side,round(error,4))
                errors[bone] = max(errors[bone],error)
            bend = bones['Forearm'+side].vector.angle(bones['Hand'+side].vector)
            max_bend = max(max_bend,math.degrees(bend))
            for name in ('Upper arm','Forearm','Hand'):
                key = name+side
                q = bones[key].matrix.to_quaternion()
                if key in last_rotation:
                    turn = 2*math.acos(min(1.,abs(q.dot(last_rotation[key]))))
                    if math.degrees(turn) > 32:
                        print('Rapid turn',frame,key,round(math.degrees(turn),2))
                    max_turn = max(max_turn,math.degrees(turn))
                last_rotation[key] = q
            foot = bones['Foot'+side]
            matrix = foot.matrix @ foot.bone.matrix_local.inverted()
            points = [matrix @ Vector((s*.345,y,.014)) for y in (-.441,.163)]
            min_sole = min(min_sole,*(p.z for p in points))
            if foot_pose(s,frame)[2]:
                if s in planted:
                    slip = max(slip,(foot.head-previous[s]).length)
                    drift = max(drift,(foot.head-planted[s]).length)
                else:
                    planted[s] = foot.head.copy()
                previous[s] = foot.head.copy()
            else:
                planted.pop(s,None)
    print('Max IK error',errors,'minimum sole', min_sole,'stance slip',slip,'max drift',drift)
    print('Max wrist bend',max_bend,'max arm rotation/frame',max_turn)
    assert max_bend < 60 and max_turn < 45
    assert errors['Shin'] < .001 and errors['Forearm'] < .001
    assert min_sole >= 0 and slip < .0001 and drift < .0002
    scene.frame_set(64)


def gallery(rig):
    scene.cycles.samples = 20
    still('hand-open',16,aim=(.84,-.18,1.56),size=.78,elevation=6,pixels=(800,850))
    curl(rig,'.R',.83)
    still('hand-grip',-33,aim=(-.84,-.18,1.63),size=.78,elevation=-14,pixels=(800,850))
    curl(rig,'.R',0)
    for label, angle in [('front',0),('profile',90),('back',180),('three-quarter',36)]:
        still(label,angle,size=5.12,aim=(0,0,2.25),elevation=4,pixels=(1080,1350))
    for mood in ['Base','Happy','Angry','Surprise','Sad','Wink']:
        expression(rig,mood)
        still('face-'+mood,14,aim=(0,0,3.71),size=1.93,elevation=3,pixels=(960,960))
    expression(rig)


def test_frames():
    folder = Path('/workspace/scratch/iskra-poses')
    folder.mkdir(exist_ok=True,parents=True)
    scene.cycles.samples = 3
    scene.render.resolution_percentage = 40
    for frame in KEY_POSES:
        scene.frame_set(frame)
        scene.render.filepath = str(folder / f'pose{frame:03}.png')
        bpy.ops.render.render(write_still=True)
