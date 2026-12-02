"""Transfer the Adventurer object-animation cycle to the Come Along blockout.

blender -b Adventurer_Walk_and_Dance.blend --python animate_come_along.py -- \
  Come_Along_Character_Blockout.blend Come_Along_Walk_and_Dance.blend
"""
import sys
from pathlib import Path

import bpy
from mathutils import Matrix

source = bpy.context.scene
blockout, output = map(Path, sys.argv[sys.argv.index("--") + 1:])
names = ["Dancer root", "Torso", "Head"]
names += [joint + suffix for suffix in ("", ".001")
          for joint in ("Shoulder", "Elbow", "Hip", "Knee", "Ankle")]
frames = range(source.frame_start, source.frame_end + 1, 2)
frames = sorted(set(frames) | {source.frame_end})
motion = {}
for frame in frames:
    source.frame_set(frame)
    motion[frame] = {
        name: (source.objects[name].location.copy(),
               source.objects[name].rotation_euler.to_quaternion())
        for name in names
    }
fps, fps_base = source.render.fps, source.render.fps_base
bpy.ops.wm.open_mainfile(filepath=str(blockout.resolve()))
scene = bpy.context.scene
scene.frame_start, scene.frame_end = frames[0], frames[-1]
scene.render.fps, scene.render.fps_base = fps, fps_base


def pivot(name, location, parent=None):
    obj = bpy.data.objects.new("Motion · " + name, None)
    scene.collection.objects.link(obj)
    obj.empty_display_size = .045
    obj.parent = parent
    obj.matrix_world = Matrix.Translation(location)
    obj.rotation_mode = "QUATERNION"
    bpy.context.view_layer.update()
    return obj


def attach(obj, parent):
    world = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_world = world


rig = {"Dancer root": pivot("Dancer root", (0, 0, .91))}
rig["Torso"] = pivot("Torso", (0, 0, 1.12), rig["Dancer root"])
rig["Head"] = pivot("Head", (0, 0, 1.49), rig["Torso"])
for obj in list(scene.objects):
    if obj.name.startswith(("Head", "Hair", "Curl", "Eye", "Iris", "Ear", "Nose", "Neck")):
        attach(obj, rig["Head"])
for name in ("Jacket torso", "Denim hips"):
    attach(scene.objects[name], rig["Torso" if name == "Jacket torso" else "Dancer root"])
for suffix, side, sign in (("", "R", -1), (".001", "L", 1)):
    for name, point, parent in [
        ("Shoulder", (.205, 0, 1.36), "Torso"),
        ("Elbow", (.43, 0, 1.205), "Shoulder"+suffix),
        ("Hip", (.127, 0, .88), "Dancer root"),
        ("Knee", (.148, 0, .50), "Hip"+suffix),
        ("Ankle", (.153, 0, .22), "Knee"+suffix),
    ]:
        rig[name+suffix] = pivot(name+suffix, (sign*point[0], *point[1:]), rig[parent])
    for mesh, joint in [("Sleeve", "Shoulder"), ("Forearm", "Elbow"), ("Hand", "Elbow"),
                        ("Shorts", "Hip"), ("Leg", "Knee"), ("Sock", "Ankle"), ("Boot", "Ankle")]:
        attach(scene.objects[f"{mesh} {side}"], rig[joint+suffix])
base = rig["Dancer root"].location.copy()
for index, frame in enumerate(frames):
    for name, obj in rig.items():
        position, rotation = motion[frame][name]
        rest_position, rest_rotation = motion[frames[0]][name]
        obj.rotation_quaternion = rest_rotation.inverted() @ rotation
        obj.keyframe_insert("rotation_quaternion", frame=frame)
        if name == "Dancer root":
            delta = position - rest_position
            obj.location = base + delta
            obj.keyframe_insert("location", frame=frame)
scene.frame_set(frames[0])
scene.timeline_markers.new("Walk", frame=frames[0])
scene.timeline_markers.new("Dance", frame=121)
bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()))
