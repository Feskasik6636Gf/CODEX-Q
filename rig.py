"""Iskra's armature, smooth skin weights, IK controls and facial channels."""
import math
import bpy
from mathutils import Vector, Euler, Matrix
from studio import scene

SIDES = [(-1, '.R'), (1, '.L')]
MOODS = ('Happy', 'Angry', 'Surprise', 'Sad', 'Wink', 'Blink', 'Talk')


def skeleton():
    data = bpy.data.armatures.new('Iskra • bones')
    rig = bpy.data.objects.new('Iskra • controls', data)
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    data.display_type = 'STICK'
    rig.show_in_front = True
    bpy.ops.object.mode_set(mode='EDIT')
    edit = data.edit_bones

    def add(label, start, end, parent=None, control=False):
        bone = edit.new(label)
        bone.head, bone.tail = start, end
        bone.use_deform = not control
        if parent:
            bone.parent = edit[parent]
            bone.use_connect = (bone.head - bone.parent.tail).length < .00001

    add('Pelvis',(0,0,1.94),(0,0,2.11))
    add('Body',(0,0,2.11),(0,0,3.09),'Pelvis')
    add('Neck',(0,0,3.09),(0,0,3.24),'Body')
    add('Head',(0,0,3.24),(0,0,4.17),'Neck')
    for s, side in SIDES:
        shoulder = (.495*s,0,2.925)
        elbow = (.69*s,.065,2.31)
        wrist = (.829*s,-.165,1.71)
        palm = (.847*s,-.19,1.55)
        hip = (.285*s,0,1.94)
        knee = (.314*s,-.085,1.045)
        ankle = (.345*s,0,.21)
        toe = (.345*s,-.38,.105)
        add('Clavicle'+side, (.12*s,0,2.885), shoulder, 'Body')
        add('Upper arm'+side,shoulder,elbow,'Clavicle'+side)
        add('Forearm'+side,elbow,wrist,'Upper arm'+side)
        add('Hand'+side,wrist,palm,'Forearm'+side)
        add('Thigh'+side,hip,knee,'Pelvis')
        add('Shin'+side,knee,ankle,'Thigh'+side)
        add('Foot'+side,ankle,toe,'Shin'+side)
        add('Wrist IK'+side,wrist,palm,control=True)
        add('Ankle IK'+side,ankle,toe,control=True)
        add('Knee pole'+side,(s*.33,-1.3,1.05),(s*.33,-1.3,1.25),control=True)
        add('Elbow pole'+side,(s*.98,1.18,2.35),(s*.98,1.18,2.53),control=True)
        for i, (dx,length) in enumerate(zip([-.088,-.029,.03,.089],[.211,.238,.218,.171])):
            start_name = 'Hand'+side
            def joint(t):
                return (s*(.847+dx*(1+.29*t)), -.19-.056*t*t,1.55-length*t)
            for j, (a,b) in enumerate([(0,.46),(.46,.73),(.73,1)]):
                name = f'Finger {i}.{j}'+side
                add(name,joint(a),joint(b),start_name)
                start_name = name
        add('Thumb 0'+side,(s*.79,-.184,1.654),(s*.713,-.24,1.563),'Hand'+side)
        add('Thumb 1'+side,(s*.713,-.24,1.563),(s*.687,-.27,1.48),'Thumb 0'+side)
    bpy.ops.object.mode_set(mode='OBJECT')
    controls = data.collections.new('IK • hands and feet')
    fingers = data.collections.new('Fingers')
    body = data.collections.new('Spine and limbs')
    for bone in data.bones:
        if not bone.use_deform:
            controls.assign(bone)
            bone.color.palette = 'THEME04'
        elif bone.name.startswith(('Thumb','Finger')):
            fingers.assign(bone)
        else:
            body.assign(bone)
    for key in (*MOODS, 'Lift hem'):
        rig[key] = 0.
        rig.id_properties_ui(key).update(min=0., max=1., default=0.)
    return rig


def constrain(rig):
    bones = rig.pose.bones
    for s, side in SIDES:
        for limb, tip, target, pole in [('Forearm','Hand','Wrist IK','Elbow pole'),
                                        ('Shin','Foot','Ankle IK','Knee pole')]:
            end = bones[limb+side]
            ik = end.constraints.new('IK')
            ik.target, ik.subtarget = rig, target+side
            ik.pole_target, ik.pole_subtarget = rig, pole+side
            ik.chain_count = 2
            ik.use_stretch = False
            # Calibrate the pole in the rest plane, preserving the authored bend.
            axis = (end.bone.tail_local-end.parent.bone.head_local).normalized()
            def radius(point):
                vec = point-end.parent.bone.head_local
                return (vec-axis*vec.dot(axis)).normalized()
            wanted = radius(end.bone.head_local)
            bpy.context.view_layer.update()
            current = radius(end.head)
            delta = math.atan2(axis.dot(current.cross(wanted)), current.dot(wanted))
            ik.pole_angle = delta
            bpy.context.view_layer.update()
            if (radius(end.head)-wanted).length > .03:
                ik.pole_angle = -delta
            rotation = bones[tip+side].constraints.new('COPY_ROTATION')
            rotation.target, rotation.subtarget = rig, target+side
    bpy.context.view_layer.update()


def weights(tag, z):
    side = tag[-2:]
    def bend(first, second, joint, radius):
        blend = min(1.,max(0.,.5 + .5*(joint-z)/radius))
        blend = blend*blend*(3-2*blend)
        return [(first+side,1-blend),(second+side,blend)]
    if tag == 'Body' and z < 2.38:
        # The hem follows the hips while the shoulders twist independently.
        t = max(0., (z-1.84)/.54)
        upper = t*t*(3-2*t)
        return [('Pelvis',1-upper),('Body',upper)]
    if tag.startswith('Arm'):
        return bend('Upper arm','Forearm',2.31,.164)
    if tag.startswith('Leg'):
        return bend('Thigh','Shin',1.045,.153)
    if tag.startswith('Digit'):
        i = int(tag[5])
        length = [.211,.238,.218,.171][i]
        joint = int(z < 1.55-.60*length)
        return bend(f'Finger {i}.{joint}',f'Finger {i}.{joint+1}',
                    1.55-length*(.46 if joint==0 else .73),.026)
    if tag.startswith('Thumb'):
        return bend('Thumb 0','Thumb 1',1.563,.032)
    return [(tag,1.)]


def bind(parts):
    rig = skeleton()
    constrain(rig)
    for obj, tag in parts.items():
        for v in obj.data.vertices:
            for label, value in weights(tag, v.co.z):
                if value > 0:
                    assert label in rig.data.bones, label
                    group = obj.vertex_groups.get(label) or obj.vertex_groups.new(name=label)
                    group.add([v.index],value,'REPLACE')
        deform = obj.modifiers.new('Iskra • skin', 'ARMATURE')
        deform.object = rig
        deform.use_deform_preserve_volume = True
        obj.modifiers.move(len(obj.modifiers)-1,0)
        obj.parent = rig
        if obj.data.shape_keys:
            for block in list(obj.data.shape_keys.key_blocks)[1:]:
                driver = block.driver_add('value').driver
                driver.type = 'SUM'
                var = driver.variables.new()
                var.name = 'expression'
                var.targets[0].id = rig
                var.targets[0].data_path = '["'+block.name+'"]'
    bpy.context.view_layer.update()
    return rig


def expression(rig, mood='', value=1., frame=None):
    for key in MOODS:
        rig[key] = float(value if key == mood else 0)
        if frame is not None:
            rig.keyframe_insert(data_path='["'+key+'"]', frame=frame)
    rig.update_tag()


def control(rig, name, position=None, rotation=(0,0,0), frame=None):
    # IK controllers are independent world-space handles. Child rotations use
    # their rest axes to express the requested pitch, yaw and roll.
    bone = rig.pose.bones[name]
    rest = bone.bone.matrix_local.to_3x3()
    if position is not None:
        bone.location = rest.inverted() @ (Vector(position)-bone.bone.head_local)
    rot = rotation
    if not isinstance(rot, Matrix):
        rot = Euler(tuple(math.radians(a) for a in rotation)).to_matrix()
    quat = (rest.inverted() @ rot @ rest).to_quaternion()
    if quat.dot(bone.rotation_quaternion) < 0:
        quat.negate()
    bone.rotation_quaternion = quat
    if frame is not None:
        bone.keyframe_insert(data_path='rotation_quaternion',frame=frame)
        if position is not None:
            bone.keyframe_insert(data_path='location',frame=frame)


def curl(rig, side, strength, frame=None, fingers=None, fan=0.):
    s = 1 if side=='.L' else -1
    if fingers is None:
        fingers = [strength]*4
    for i, amount in enumerate(fingers):
        for j, degrees in enumerate((54,66,38)):
            spread = (1.5-i)*s*fan if j == 0 else 0.
            control(rig,f'Finger {i}.{j}'+side,
                    rotation=(-degrees*amount,spread,0),frame=frame)
    control(rig,'Thumb 0'+side,rotation=(-26*strength,-s*38*strength,0),frame=frame)
    control(rig,'Thumb 1'+side,rotation=(-36*strength,0,0),frame=frame)


def check(rig):
    bpy.context.view_layer.update()
    print('Bones',len(rig.pose.bones))
    for _, side in SIDES:
        for name,goal in [('Forearm','Wrist IK'),('Shin','Ankle IK')]:
            end = rig.pose.bones[name+side]
            target = rig.pose.bones[goal+side]
            print(name+side,'joint',tuple(round(x,4) for x in end.head),
                  'IK error',round((end.tail-target.head).length,5))
