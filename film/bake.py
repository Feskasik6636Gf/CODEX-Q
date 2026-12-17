"""Bake the authored model and the film's reusable mesh parts in Blender."""
from pathlib import Path
from math import pi, cos, sin, copysign
import bpy
import numpy as np

DIR = Path(__file__).resolve().parent
scene = bpy.context.scene
parts = {}
def collect(name, ob, centre=(0,0,0), solid=None, stroke=0.0):
    ob = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = ob.to_mesh()
    mesh.calc_loop_triangles()
    m = np.array(ob.matrix_world, dtype=float)
    p = np.empty((len(mesh.vertices),3),'f')
    n = np.empty_like(p)
    mesh.vertices.foreach_get('co',p.ravel())
    mesh.vertices.foreach_get('normal',n.ravel())
    p = p @ m[:3,:3].T + m[:3,3] - centre
    n = n @ m[:3,:3].T
    p,n = [v[:,[0,2,1]]*[1,1,-1] for v in (p,n)]
    ids = np.empty((len(mesh.loop_triangles),3),'i')
    mesh.loop_triangles.foreach_get('vertices',ids.ravel())
    c = solid or list(ob.data.materials[0].diffuse_color[:3])
    if not solid:
        c = [min(1.,1.055*(v**(1/2.4))-.055) if v>.0031308 else v*12.92 for v in c]
    attrs = np.column_stack((p,n,np.tile([*c,stroke],(len(n),1))))
    parts.setdefault(name,[]).append(attrs[ids.ravel()].astype('f'))
    ob.to_mesh_clear()

rig = next(o for o in scene.objects if o.type == 'ARMATURE')
rig.data.pose_position = 'REST'
faces = []
for ob in list(scene.objects):
    if ob.parent != rig or ob.type!='MESH':
        continue
    for mod in list(ob.modifiers):
        if mod.type=='SUBSURF':
            mod.levels = 0 if len(ob.data.vertices)>130 else 1
        elif mod.type!='SUBSURF':
            ob.modifiers.remove(mod)
    if ob.data.shape_keys:
        ob.data.shape_keys.animation_data_clear()
        for key in list(ob.data.shape_keys.key_blocks)[1:]:
            key.value = 0
    if ob.name.startswith(('Smile','Mouth cavity','Eye.')):
        faces.append(ob)
bpy.context.view_layer.update()
for ob in list(scene.objects):
    if ob.parent!=rig or ob.type!='MESH' or ob in faces:
        continue
    groups = [g.name for g in ob.vertex_groups]
    if 'Head' in groups:
        collect('cap',ob,(0,0,3.71),stroke=.021 if ob.name.startswith(('Face','Slouched','Ribbed','Ear','Temple')) else 0)
    elif 'Body' in groups or 'Pelvis' in groups:
        collect('hood',ob,(0,0,2.4),stroke=.021 if ob.name.startswith(('Fleece','Draped','Cowl','Elastic')) else 0)
    elif ob.name.endswith('.L') and 'Foot.L' in groups:
        collect('sneaker',ob,(.345,-.13,.14),stroke=.012)
    elif ob.name.endswith('.L') and any(g.startswith(('Hand','Thumb','Finger')) for g in groups):
        collect('palm',ob,(.828,-.158,1.721),stroke=.006)
for mood in ['Base','Happy','Wink','Angry','Surprise','Sad','Talk','Blink']:
    for ob in faces:
        for k in list(ob.data.shape_keys.key_blocks)[1:]:
            k.value = float(k.name==mood)
    bpy.context.view_layer.update()
    for ob in faces:
        collect(mood,ob,(0,0,3.71))

def save_mesh(key,vertices,faces,smooth=True):
    data=bpy.data.meshes.new(key)
    data.from_pydata(vertices,[],faces)
    for f in data.polygons:
        f.use_smooth=smooth
    obj=bpy.data.objects.new(key,data)
    scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    collect(key,obj,solid=[1,1,1])

def loft(key,rows,exponent=1,segments=16):
    vertices, faces = [],[]
    def power(t):
        return copysign(abs(t)**exponent,t)
    for i,(z,r,x) in enumerate(rows):
        for j in range(segments):
            t=2*pi*j/segments
            vertices.append((x+r*power(cos(t)),r*power(sin(t)),z))
            if i:
                a=(i-1)*segments+j
                b=(i-1)*segments+(j+1)%segments
                faces.append((a,b,b+segments,a+segments))
    faces.extend([tuple(reversed(range(segments))),tuple(range(len(vertices)-segments,len(vertices)))])
    save_mesh(key,vertices,faces)

loft('orb',[(sin(t*pi/16),max(.002,cos(t*pi/16)),0) for t in range(-8,9)],segments=24)
loft('limb',[(-1,.1,0),(-.95,.71,0),(-.86,.94,0),(-.74,1,0),(.74,1,0),(.86,.94,0),(.95,.71,0),(1,.1,0)],segments=12)
loft('sweater',[(-1,.76,0),(-.92,.95,0),(-.71,1,0),(.62,.98,0),(.86,.88,0),(1,.46,0)],.72)
loft('lock',[(-1,.3,-.42),(-.62,.92,-.32),(-.13,1,-.05),(.27,.82,.17),(.65,.44,.58),(1,.01,1)])
loft('drum',[(-1,.9,0),(-.94,1,0),(.94,1,0),(1,.9,0)],segments=24)
loft('block',[(-1,.91,0),(-.94,.992,0),(.94,.992,0),(1,.91,0)],.115)
loft('hat',[(-.1,.99,0),(0,1,0),(.36,.94,0),(.71,.75,0),(.94,.4,0),(1,.08,0)],segments=24)
loft('tri',[(-1,.97,0),(1,.01,0)],segments=3)
loft('lid',[(-.95,.08,0),(-.79,.41,0),(-.43,.73,0),(.06,.94,0),(.85,1.,0),(1.,.92,0)],.91)
save_mesh('box',[(x,y,z) for x in (-1,1) for y in (-1,1) for z in (-1,1)],
          [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],False)
# Typeset signs as actual triangulated Blender font meshes.
texts = ['LIVE','VANCE   VS   HERO','00   :   00','ALL STAR ARENA','FINAL MATCH',
         'CITY TRANSIT','DOWNTOWN','07   BUS STOP','END ZONE    07','ARCADE','MOON CAFE',
         '24  MART','LUNA   RECORDS','CORNER MARKET','HONEY BAKERY','DAILY BREAD',
         'MARKET','$ 2.99','PICKLES','BT  218','WHY','WHY WON\'T YOU','FIGHT BACK?!',
         'YO','YOU','YOU DIDN\'T','RUN.','OPEN','07','LIVE SPORTS']
font_path=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
font=bpy.data.fonts.load(str(font_path)) if font_path.exists() else None
for text in texts:
    data=bpy.data.curves.new(text,'FONT')
    data.body=text
    data.align_x='CENTER'
    data.align_y='CENTER'
    data.resolution_u=3
    if font:
        data.font=font
    ob=bpy.data.objects.new(text,data)
    scene.collection.objects.link(ob)
    ob.rotation_euler.x=pi/2
    bpy.context.view_layer.update()
    collect('txt'+text,ob,solid=[1,1,1])
    a=parts['txt'+text][0]
    a[:,:2]-=(a[:,:2].max(axis=0)+a[:,:2].min(axis=0))*.5
    a[:,:2]/=np.max(abs(a[:,:2]),axis=0)
table = {k:np.concatenate(v) for k,v in parts.items()}
np.savez_compressed(DIR/'meshes.npz',**table)
print({name:len(value)//3 for name,value in table.items() if not name.startswith('txt')})
