from pathlib import Path
import math
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = 'Mosi and the Giant Mango'
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_end = 360
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.filepath = '//Mosi_and_the_Giant_Mango'
scene.world = bpy.data.worlds.new('Evening Sky')
scene.world.color = (.22, .22, .22)

def material(name, color, roughness=.45):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1)
    shader.inputs['Roughness'].default_value = roughness
    return mat

plum = material('Mosi • warm plum', (.34,.13,.19))
ink = material('Mosi • dark details', (.035,.022,.055))
cream = material('Mosi • cream', (.94,.84,.62))
teal = material('Mosi • teal vest', (.025,.42,.38))
gold = material('Mosi • yellow scarf', (1,.55,.025))
wing = material('Mosi • pale blue wings', (.27,.68,.84), .24)
orange = material('Mango • apricot', (1,.28,.025))
leaf = material('Garden • leaf green', (.10,.40,.13))
earth = material('Garden • moss', (.07,.24,.16))
door = material('Garden • raspberry door', (.42,.074,.14))

def empty(name):
    obj = bpy.data.objects.new(name, None)
    scene.collection.objects.link(obj)
    obj.empty_display_size = .25
    return obj

def shape(name, loc, scale, mat, root=None, tilt=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16)
    obj = bpy.context.object
    obj.name = name
    obj.parent = root
    obj.location, obj.scale = loc, scale
    obj.rotation_euler.y = tilt
    obj.data.materials.append(mat)
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj

mosi = empty('Mosi • move this control')
shape('Vest',(0,0,.57),(.23,.17,.32),teal,mosi)
shape('Abdomen',(-.03,.15,.48),(.23,.24,.29),plum,mosi)
shape('Head',(0,-.015,1.03),(.30,.25,.27),plum,mosi)
shape('Scarf',(0,-.02,.81),(.245,.19,.075),gold,mosi)
shape('Scarf tail',(-.24,.015,.73),(.065,.035,.18),gold,mosi,.85)
shape('Proboscis',(.13,-.26,.96),(.055,.19,.038),ink,mosi)
wings = []
arms, gloves, legs, shoes, pupils = [], [], [], [], []
for side in [-1,1]:
    x = side*.13
    shape('Eye',(x,-.233,1.09),(.105,.055,.113),cream,mosi)
    pupils.append(shape('Pupil',(x+.033,-.277,1.09),(.048,.027,.068),ink,mosi))
    shape('Eye highlight',(x+.044,-.300,1.119),(.019,.012,.021),cream,mosi)
    shape('Antenna',(x,.02,1.33),(.025,.025,.16),ink,mosi,side*.32)
    shape('Antenna tip',(side*.18,.02,1.48),(.039,.039,.039),gold,mosi)
    wings.append(shape('Wing',(side*.27,.15,.78),(.24,.035,.13),wing,mosi,side*-.50))
    arms.append(shape('Arm',(side*.23,-.055,.59),(.058,.055,.17),plum,mosi,side*-.40))
    gloves.append(shape('Glove',(side*.29,-.065,.46),(.068,.064,.071),cream,mosi))
    legs.append(shape('Leg',(x,0,.24),(.046,.056,.15),ink,mosi))
    shoes.append(shape('Sneaker',(x,-.055,.13),(.085,.14,.069),cream,mosi))

mango = empty('Mango • rolling control')
shape('Mango fruit',(0,0,0),(.49,.41,.53),orange,mango,.23)
shape('Stem',(.10,0,.48),(.042,.039,.112),ink,mango,.25)
shape('Mango leaf',(.24,0,.54),(.16,.046,.059),leaf,mango,-.25)

shape('Garden floor',(0,0,-.23),(12,9,.27),earth)
shape('Burrow mound',(1.10,.63,.45),(.63,.48,.65),leaf)
shape('Burrow door',(1.10,.195,.40),(.28,.055,.39),door)
shape('Door knob',(1.25,.139,.39),(.041,.031,.041),gold)
for i in range(11):
    x = (i-5)*.72
    shape('Background shrub',(x,1.7+.24*math.sin(i),.24),(.54,.44,.44+.18*math.cos(i)),earth)

def aim(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()

bpy.ops.object.camera_add(location=(.05,-8,3.1))
camera = bpy.context.object
camera.name = 'Vertical Short Camera'
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 5.7
aim(camera,(0,0,1.15))
scene.camera = camera
for name, loc, power, color, size in [
    ('Warm key',(-3,-4,5),650,(1,.73,.48),4),
    ('Soft fill',(3,-3,3),300,(.54,.76,1),3),
    ('Sunset rim',(1,3,4),800,(1,.49,.21),3),
]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.data.energy, obj.data.color, obj.data.shape, obj.data.size = power, color, 'DISK', size
    aim(obj,(0,0,.6))

def smoothstep(value):
    return value * value * (3 - 2 * value)

def sample(keys, frame):
    for (first, start), (last, end) in zip(keys, keys[1:]):
        if frame <= last:
            return start.lerp(end, smoothstep((frame - first) / (last - first)))
    return keys[-1][1]

def pose_segment(obj, start, end, frame):
    direction = end - start
    obj.location = (start + end) * .5
    obj.rotation_euler = direction.to_track_quat('Z', 'Y').to_euler()
    obj.scale.z = direction.length * .58
    for channel in ('location', 'rotation_euler', 'scale'):
        obj.keyframe_insert(data_path=channel, frame=frame)

root_keys = [(f, Vector(xyz)) for f, xyz in [
    (1,(-1.44,0,.64)), (36,(-1.05,0,.07)), (43,(-1.03,0,-.06)),
    (55,(-1.03,0,0)), (78,(-.99,0,0)), (102,(-.95,0,-.08)),
    (121,(-.98,0,0)), (149,(-.94,0,-.12)), (163,(-.89,0,-.10)),
    (173,(-.46,0,.84)), (182,(.023,0,1.003)), (246,(.54,0,1.02)),
    (260,(.69,0,1.04)), (269,(.84,-.22,.70)), (281,(1.00,-.39,-.10)),
    (294,(1.01,-.39,.02)), (310,(1.01,-.39,0)), (360,(1.01,-.39,0)),
]]
lean_keys = [(f, Vector((angle,0,0))) for f, angle in [
    (1,-9),(37,8),(55,0),(78,12),(102,23),(121,14),(149,28),(163,32),
    (173,19),(182,-10),(221,15),(246,-13),(260,12),(281,19),(305,0),(360,0),
]]

for frame in range(1,361):
    progress = min(1, max(0, (frame-157)/103))
    distance = .80 * smoothstep(progress)
    fruit_x = -.06 + distance
    mango.location = (fruit_x,0,.53 + .023*math.sin(distance*8)**2)
    mango.rotation_euler.y = distance/.50
    mango.keyframe_insert(data_path='location',frame=frame)
    mango.keyframe_insert(data_path='rotation_euler',index=1,frame=frame)

    root = sample(root_keys,frame)
    if 182 <= frame <= 260:
        root.x = fruit_x - .035
        root.z = 1.00 + .035*math.sin(progress*math.tau*2)
    mosi.location = root
    mosi.rotation_euler.y = math.radians(sample(lean_keys,frame).x)
    mosi.rotation_euler.z = -.28 * math.sin(math.pi*min(1,max(0,(frame-75)/220)))
    mosi.keyframe_insert(data_path='location',frame=frame)
    mosi.keyframe_insert(data_path='rotation_euler',frame=frame)
    orientation = mosi.rotation_euler.to_matrix()
    to_local = orientation.transposed()

    push = smoothstep(min(1,max(0,(frame-64)/23))) * smoothstep(min(1,max(0,(169-frame)/8)))
    balance = smoothstep(min(1,max(0,(frame-168)/14))) * smoothstep(min(1,max(0,(280-frame)/16)))
    for i, side in enumerate((-1,1)):
        hand = Vector((side*(.29+.23*balance),-.08,.47+.32*balance))
        contact = to_local @ (Vector((fruit_x-.41,-.19 if i else .045,.64 if i else .51))-root)
        hand = hand.lerp(contact,push)
        pose_segment(arms[i],Vector((side*.20,-.045,.72)),hand,frame)
        gloves[i].location = hand
        gloves[i].keyframe_insert(data_path='location',frame=frame)

        foot = Vector((side*.13,-.055,.10))
        if 36 <= frame <= 162 or frame >= 281:
            anchor_x = (-1.03 if frame < 163 else 1.01) + side*.15
            foot = to_local @ (Vector((anchor_x,root.y-.05,.105))-root)
        elif 182 <= frame <= 260:
            foot.x *= 1.38
            foot.z += .05 + .035*math.sin(progress*math.tau*2+side)
        pose_segment(legs[i],Vector((side*.13,0,.38)),foot,frame)
        shoes[i].location = foot
        shoes[i].rotation_euler.y = -mosi.rotation_euler.y if frame <= 162 or frame >= 281 else 0
        shoes[i].keyframe_insert(data_path='location',frame=frame)
        shoes[i].keyframe_insert(data_path='rotation_euler',index=1,frame=frame)

        flight = 1 if frame < 44 or 162 < frame < 186 or 260 < frame < 281 else .27
        wings[i].rotation_euler.z = side * flight * .72 * math.sin(frame*math.tau/5)
        wings[i].keyframe_insert(data_path='rotation_euler',index=2,frame=frame)
        pupils[i].location.x = side*.13+.033*(1-smoothstep(min(1,max(0,(frame-293)/20))))
        pupils[i].keyframe_insert(data_path='location',index=0,frame=frame)

for frame,label in [(1,'Mosi lands'),(73,'Push the mango'),(157,'Mango rolls'),(265,'It carried me home')]:
    scene.timeline_markers.new(label,frame=frame)

notes = bpy.data.texts.new('START HERE')
notes.write("""MOSI AND THE GIANT MANGO
15-second vertical blocking scene for Little Wonders.

Press Space to preview. Use the timeline markers to find each story beat.
Mosi and Mango each have a named parent control in the Outliner.
Mosi uses baked transform keys for hand contact, planted shoes,
wingbeats and landing recovery. Edit the build script to revise the motion.
Output is set to an H.264 MP4 beside this blend file.
No dialogue or soundtrack is embedded in the starter scene.
""")
scene.frame_set(103)
bpy.context.view_layer.update()
for name in ('Head','Mango fruit','Burrow door'):
    pt = world_to_camera_view(scene,camera,bpy.data.objects[name].matrix_world.translation)
    assert 0<pt.x<1 and 0<pt.y<1, name
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.region_3d.view_perspective = 'CAMERA'
bpy.ops.object.select_all(action='DESELECT')
mosi.select_set(True)
bpy.context.view_layer.objects.active = mosi
bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).resolve().parent / 'Mosi_Animation_Starter.blend'), compress=True)
