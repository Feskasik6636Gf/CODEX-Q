"""Five-second tracked walk, wave and review poses at 30 fps."""
import math
from math import sin, cos, pi
import bpy
from mathutils import Vector
from studio import scene, cam, feet, ground, view, still, flat
from rig import control, curl, expression, SIDES


def ease(t):
    t = min(1., max(0., t))
    return t*t*(3-2*t)


def channel(frame, points):
    for (a,x), (b,y) in zip(points,points[1:]):
        if frame <= b:
            return x + (y-x)*ease((frame-a)/(b-a))
    return points[-1][1]


def stride(phase):
    # During stance the ankle cancels all root translation. In swing, the
    # leading toe rolls up for landing and the hind heel leaves first.
    t = max(0, 2*phase-1)
    y = .34 - phase*1.36 + 1.36*ease(t)
    lift = sin(pi*t)**2
    return y, .202+.21*lift, 17*sin(2*pi*t)*lift


def walk(rig, f):
    phase = (f-1)/30
    center = -phase*1.36
    sway = .06*sin(2*pi*phase)
    pitch = 2 + .8*sin(4*pi*phase)
    swing = cos(2*pi*phase)
    z = 1.873 - .031*cos(4*pi*phase+.26)
    control(rig,'Pelvis',(sway,center,z),rotation=(0,0,-3*swing),frame=f)
    control(rig,'Body',rotation=(pitch,1.7*sin(2*pi*phase),7*swing),frame=f)
    wave = channel(f, [(1,0),(29,0),(55,1),(102,1),(128,0)])
    azimuth = channel(f,[(1,40),(39,23),(94,-12),(150,-47)])
    control(rig,'Head',rotation=(-pitch+1.5*sin(4*pi*phase-.5), -5*wave,
            azimuth*.56-3*swing+2.0*sin(phase*2*pi)),frame=f)
    for (s,side), shadow in zip(SIDES,feet):
        local_phase = (phase + (.5 if s<0 else 0))%1
        forward, height, roll = stride(local_phase)
        x = .301*s
        control(rig,'Ankle IK'+side,(x,center-forward,height),(roll,0,4*s),f)
        control(rig,'Knee pole'+side,(s*.41,center-1.32,1.07),frame=f)
        shadow.location = (x,center-forward-.134,-.004)
        shadow.scale = (1+.8*(height-.2),1.,1.)
        shadow.keyframe_insert(data_path='location',frame=f)
        shadow.keyframe_insert(data_path='scale',frame=f)
        arm = s*cos(phase*2*pi-.29)
        wrist = Vector((s*.819+sway,-.16+.376*arm,1.764+.086*arm*arm+z-1.875))
        pole = Vector((s*1.04,1.13,2.32))
        rotation = (15*arm-4, -s*5, s*18)
        strength = .38+.09*arm
        if s>0:
            # Move the hand out before lifting it to keep the elbow clear of the body.
            beat = sin((f-54)*2*pi/24)
            arc = sin(pi*wave)
            wrist = wrist.lerp(Vector((1.10+sway,-.343,3.24+.048*beat)),wave)
            wrist.x += .55*arc + .067*wave*beat
            wrist.y -= .2*arc
            pole = pole.lerp(Vector((1.6,.12,1.42)),wave)
            rotation = ((1-wave)*rotation[0], -5-wave*(157+22*beat), (1-wave)*18)
            strength *= (1-wave)
        wrist.y += center
        pole.y += center
        control(rig,'Wrist IK'+side,wrist,rotation,f)
        control(rig,'Elbow pole'+side,pole,frame=f)
        curl(rig,side,strength,f)
    ground.location.y = center
    ground.keyframe_insert(data_path='location',frame=f)
    blink = max(0.,1-abs(f-21)/3,1-abs(f-128)/3)
    smile = channel(f,[(1,0),(43,0),(58,1),(83,1),(98,0)])
    if blink:
        expression(rig,'Blink',blink,f)
    else:
        expression(rig,'Happy',smile,f)
    view(azimuth,(.13*wave,center,2.22),5.22,7,(800,960))
    cam.keyframe_insert(data_path='location',frame=f)
    cam.keyframe_insert(data_path='rotation_euler',frame=f)


def track():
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


def animate(rig):
    scene.frame_start,scene.frame_end = 1,150
    for frame, name in [(1,'Step'),(21,'Blink'),(31,'Raise'),(58,'Wave'),(104,'Lower'),(128,'Blink')]:
        scene.timeline_markers.new(name,frame=frame)
    for f in range(1,151):
        walk(rig,f)
    track()
    scene.cycles.samples = 10
    scene.render.filepath = '//walk/'
    scene.frame_set(66)


def validate(rig):
    bones = rig.pose.bones
    errors = {'Shin':0.,'Forearm':0.}
    speeds = {}
    min_sole = 1.
    slip = 0.
    for f in range(1,151):
        scene.frame_set(f)
        for s, side in SIDES:
            for bone, target in [('Shin','Ankle IK'),('Forearm','Wrist IK')]:
                end = bones[bone+side]
                goal = bones[target+side]
                errors[bone] = max(errors[bone],(end.tail-goal.head).length)
            foot = bones['Foot'+side]
            matrix = foot.matrix @ foot.bone.matrix_local.inverted()
            points = [matrix @ Vector((s*.345,y,.014)) for y in (-.441,.163)]
            min_sole = min(min_sole,*(p.z for p in points))
            phase = ((f-1+(15 if s<0 else 0)) % 30)/30
            if f > 1 and 0 < phase <= .5:
                slip = max(slip,(foot.head-speeds[s]).length)
            speeds[s] = foot.head.copy()
    print('Max IK error',errors,'minimum sole', min_sole,'stance slip',slip)
    assert errors['Shin'] < .001 and errors['Forearm'] < .001
    assert min_sole >= 0 and slip < .0001
    scene.frame_set(66)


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
    scene.cycles.samples = 4
    scene.render.resolution_percentage = 50
    for frame in [1,8,21,35,42,48,52,60,70,82,95,107,115,120,131,147]:
        scene.frame_set(frame)
        scene.render.filepath = f'/workspace/scratch/pose{frame:03}.png'
        bpy.ops.render.render(write_still=True)
