"""Cel lighting and a small Cycles studio for the Iskra scene."""
import math
from pathlib import Path

import bpy
from mathutils import Vector

scene = bpy.context.scene
OUT = Path(__file__).resolve().parent / "renders"
OUT.mkdir(exist_ok=True)
scene.render.engine = 'CYCLES'
scene.cycles.samples = 6
# Only the camera reads emission. There is no indirect illumination to sample.
scene.cycles.use_light_tree = False
scene.cycles.max_bounces = 1
scene.cycles.transparent_max_bounces = 24
scene.cycles.use_denoising = False
scene.cycles.use_adaptive_sampling = False
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.fps = 30
scene.render.use_persistent_data = True
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'
scene.render.film_transparent = False
bpy.context.preferences.filepaths.save_version = 0


def rgb(code):
    c = [int(code[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v/12.92 if v < .04045 else ((v+.055)/1.055)**2.4 for v in c) + (1,)


class Graph:
    def __init__(self, owner):
        owner.use_nodes = True
        if isinstance(owner,bpy.types.Material):
            owner.cycles.emission_sampling = 'NONE'
        self.tree = owner.node_tree
        self.tree.nodes.clear()

    def node(self, kind, x, y, label=''):
        node = self.tree.nodes.new('ShaderNode' + kind)
        node.location = (x, y)
        node.label = label
        return node

    def feed(self, node, *values):
        for socket, value in zip(node.inputs, values):
            if isinstance(value, bpy.types.NodeSocket):
                self.tree.links.new(value, socket)
            elif value is not None:
                socket.default_value = value
        return node.outputs[0] if node.outputs else None

    def ramp(self, x, y, source, stops, mode='CONSTANT'):
        node = self.node('ValToRGB', x, y, 'Tone steps')
        ramp = node.color_ramp
        ramp.interpolation = mode
        ramp.elements.remove(ramp.elements[1])
        for i, (pos, color) in enumerate(stops):
            point = ramp.elements.new(pos) if i else ramp.elements[0]
            point.position = pos
            point.color = rgb(color)
        return self.feed(node, source)

    def dot(self, x, y, a, b):
        node = self.node('VectorMath', x, y)
        node.operation = 'DOT_PRODUCT'
        self.feed(node, a, b)
        return node.outputs['Value']


def flat(name, code):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgb(code)
    g = Graph(mat)
    emission = g.feed(g.node('Emission', 0, 0), rgb(code))
    g.feed(g.node('OutputMaterial', 220, 0), emission)
    return mat


def cel(name, shadow, mid, light, edge):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgb(mid)
    g = Graph(mat)
    geom = g.node('NewGeometry', -920, 50)
    normal = geom.outputs['Normal']
    key = g.dot(-700, 250, normal, (-.56, -.68, .47))
    tones = g.ramp(-455, 270, key, [(0, shadow), (.115, mid), (.86, light)])
    view = g.dot(-700, -60, normal, geom.outputs['Incoming'])
    # A lateral strip of warm backlight, independent of the camera's azimuth.
    side = g.dot(-700, -300, normal, (-.94, .22, .26))
    threshold = g.node('Math', -460, -190, 'Rim Light')
    threshold.operation = 'MULTIPLY'
    limit = g.feed(threshold, side, .37)
    rim = g.node('Math', -240, -90)
    rim.operation = 'LESS_THAN'
    mask = g.feed(rim, view, limit)
    result = g.feed(g.node('MixRGB', 20, 170), mask, tones, rgb(edge))
    emission = g.feed(g.node('Emission', 240, 170), result)
    g.feed(g.node('OutputMaterial', 450, 170), emission)
    return mat


def ink_shell():
    mat = bpy.data.materials.new("Ink • inverted hull")
    mat.use_backface_culling = True
    mat.diffuse_color = rgb("160F29")
    g = Graph(mat)
    back = g.node('NewGeometry', -450, 210).outputs['Backfacing']
    clear = g.node('BsdfTransparent', -240, 0).outputs[0]
    ink = g.feed(g.node('Emission', -240, -170), rgb('160F29'))
    mix = g.feed(g.node('MixShader', 0, 120), back, ink, clear)
    g.feed(g.node('OutputMaterial', 210, 120), mix)
    return mat


outline = ink_shell()
world = bpy.data.worlds.new('Dawn • seamless paper')
scene.world = world
world.cycles.sampling_method = 'NONE'
g = Graph(world)
window = g.node('TexCoord', -700, 40).outputs['Window']
split = g.node('SeparateXYZ', -470, 40)
g.feed(split, window)
color = g.ramp(-230, 40, split.outputs['Y'],
               [(0, 'C1B9DA'), (.3, 'F7EEE3'), (1, '9CBCE6')], 'EASE')
bg = g.feed(g.node('Background', 65, 40), color)
g.feed(g.node('OutputWorld', 280, 40), bg)


def contact(name, x, y, z, width, depth, opacity):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(-width, -depth, 0), (width, -depth, 0),
                      (width, depth, 0), (-width, depth, 0)], [], [(0, 1, 2, 3)])
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.location = (x, y, z)
    obj.hide_viewport = True
    mat = bpy.data.materials.new(name)
    graph = Graph(mat)
    coord = graph.node('TexCoord', -830, 0).outputs['Generated']
    dist = graph.node('VectorMath', -610, 0)
    dist.operation = 'DISTANCE'
    graph.feed(dist, coord, (.5, .5, .5))
    falloff = graph.node('MapRange', -380, 0)
    falloff.interpolation_type = 'SMOOTHERSTEP'
    alpha = graph.feed(falloff, dist.outputs['Value'], .02, .5, opacity, 0.)
    clear = graph.node('BsdfTransparent', -150, -210).outputs[0]
    dark = graph.feed(graph.node('Emission', -150, -330), rgb('443762'))
    mix = graph.feed(graph.node('MixShader', 80, 0), alpha, clear, dark)
    graph.feed(graph.node('OutputMaterial', 320, 0), mix)
    mesh.materials.append(mat)
    return obj


ground = contact('Soft pool', .08, .06, -.012, 1.6, .84, .32)
feet = [contact('Footprint', s*.345, -.14, -.004, .39, .56, .74) for s in (-1, 1)]

cam = bpy.data.objects.new('Portrait camera', bpy.data.cameras.new('Lens'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = 'ORTHO'


def view(angle=0, aim=(0, 0, 2.25), size=5.2, elevation=5, pixels=(900, 1100)):
    az = math.radians(angle)
    el = math.radians(elevation)
    direction = Vector((math.sin(az)*math.cos(el), -math.cos(az)*math.cos(el), math.sin(el)))
    cam.location = Vector(aim) + 14 * direction
    cam.rotation_euler = (-direction).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = size
    scene.render.resolution_x, scene.render.resolution_y = pixels


def layout():
    # Start the Layout workspace on the tracked camera. Modeling keeps its overlays.
    for area in bpy.data.screens['Layout'].areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.region_3d.view_perspective = 'CAMERA'
            space.region_3d.view_camera_zoom = -4
            space.overlay.show_overlays = False
            space.shading.type = 'SOLID'
            space.shading.light = 'FLAT'
            space.shading.color_type = 'MATERIAL'
            space.shading.show_backface_culling = True


def still(name, *args, **kwargs):
    view(*args, **kwargs)
    scene.render.filepath = str(OUT / (name + '.png'))
    bpy.ops.render.render(write_still=True)
