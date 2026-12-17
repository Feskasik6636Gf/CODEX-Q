"""Sunset training deck. All geometry is procedural and in world space."""
from random import Random
import bpy
from studio import scene, flat, rgb, Graph


def rooftop():
    # World colour is screen-space so the gradient stays stable during the arc.
    sky = next(n for n in scene.world.node_tree.nodes if n.type == 'VALTORGB').color_ramp
    for point, (position, code) in zip(sky.elements,
            [(0.,'BC8694'),(.48,'FFD199'),(1.,'665797')]):
        point.position = position
        point.color = rgb(code)
    sky.elements.new(.71).color = rgb('E98E89')

    # Merge the architecture into one mesh. No external textures or HDRIs.
    verts, faces, indices = [], [], []
    palette = ['AB8495','C89193','8A7998','997D97','786C8A','645879',
               'EBB297','F2BE91','EBA189','EBD2BB','BE93A3','C9ACC0']
    mats = [flat('City • '+code,code) for code in palette]
    pavement = bpy.data.materials.new('Deck • evening light')
    pavement.diffuse_color = rgb('796A83')
    graph = Graph(pavement)
    window = graph.node('TexCoord',-710,0).outputs['Window']
    split = graph.node('SeparateXYZ',-480,0)
    graph.feed(split,window)
    color = graph.ramp(-250,0,split.outputs['Y'],
                       [(0.,'625978'),(.19,'95829A'),(.37,'B98593')],'LINEAR')
    emit = graph.feed(graph.node('Emission',30,0),color)
    graph.feed(graph.node('OutputMaterial',260,0),emit)
    mats.append(pavement)

    def quad(a,b,c,d,mat):
        i = len(verts)
        verts.extend((a,b,c,d))
        faces.append((i,i+1,i+2,i+3))
        indices.append(mat)

    def front(x,y,z,w,h,mat):
        quad((x,y,z),(x+w,y,z),(x+w,y,z+h),(x,y,z+h),mat)

    def slab(x,y,z,w,d,mat):
        quad((x,y,z),(x+w,y,z),(x+w,y+d,z),(x,y+d,z),mat)

    slab(-24,-22,-.031,48,26,12)
    for x in (-2.65,2.6):
        slab(x,-14,-.028,.05,18,9)
    for y in (-5.55,1.48):
        slab(-24,y,-.029,48,.075,10)
        slab(-24,y+.11,-.029,48,.023,11)
    rng = Random(52)
    for layer, depth in enumerate((9.,6.)):
        x = -18.
        while x < 17.:
            w = rng.uniform(.94,2.65)
            top = rng.uniform(.86,1.97)-.28*layer
            y = depth+rng.uniform(0.,.38)
            col = 2*layer+rng.randrange(2)
            front(x,y,-3,w,3+top,col)
            front(x,y-.008,top-.053,w,.053,6 if layer==0 else 0)
            front(x+.15,y,top,w*.36,rng.uniform(.09,.31),col)
            for i in range(int(w/.215)):
                for j in range(4):
                    if rng.random() < .28:
                        front(x+.096+i*.215,y-.014,top-.245-j*.286,
                              .093,.101,rng.choice([0,1,6,7,8]))
            x += w+rng.uniform(.01,.26)
    front(-24,3.97,-2,48,2.23,5)
    front(-24,3.966,.18,48,.05,4)
    slab(-24,3.94,.234,48,.29,8)
    for col in range(-8,9):
        x = col*2.26
        front(x,4.,.23,.044,.41,4)
        front(x-.009,3.992,.588,.061,.014,7)
    for z in (.385,.618):
        front(-24,3.983,z,48,.022,4)
        front(-24,3.979,z+.022,48,.008,6)
    mesh = bpy.data.meshes.new('Evening skyline')
    mesh.from_pydata(verts,[],faces)
    for m in mats:
        mesh.materials.append(m)
    for face,index in zip(mesh.polygons,indices):
        face.material_index = index
    scene.collection.objects.link(bpy.data.objects.new('Rooftop court',mesh))
