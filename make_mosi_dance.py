"""Run from Blender's Scripting workspace with the Mosi starter scene open."""

import math

import bpy

BPM = 112
BARS = 4
BEATS_PER_BAR = 4

def make_dance():
    scene = bpy.context.scene
    mosi = bpy.data.objects.get("Mosi • move this control")
    if mosi is None or scene.objects.get(mosi.name) is None:
        raise RuntimeError("Open Mosi_Animation_Starter.blend before running this script.")

    # Use the character's recovered standing pose as the base for the dance.
    scene.frame_set(310)
    mosi.animation_data_clear()
    for part in mosi.children:
        part.animation_data_clear()

    parts = {
        name: sorted((part for part in mosi.children if part.name.split(".")[0] == name),
                     key=lambda part: part.location.x)
        for name in ("Arm", "Glove", "Leg", "Sneaker", "Wing")
    }
    if any(len(pair) != 2 for pair in parts.values()):
        raise RuntimeError("The starter character must have two of each animated part.")
    base = {part.name: (part.location.copy(), part.rotation_euler.copy()) for part in mosi.children}

    # Park the mango out of the way and leave the garden and lighting in place.
    mango = bpy.data.objects.get("Mango • rolling control")
    if mango:
        mango.animation_data_clear()
        mango.location.x = -1.12

    fps = scene.render.fps / scene.render.fps_base
    beats = BARS * BEATS_PER_BAR
    frames = round(beats * 60 * fps / BPM)
    scene.frame_start, scene.frame_end = 1, frames
    for marker in list(scene.timeline_markers):
        scene.timeline_markers.remove(marker)
    for bar in range(BARS):
        frame = 1 + round(bar * BEATS_PER_BAR * frames / beats)
        scene.timeline_markers.new(f"Dance bar {bar + 1}", frame=frame)

    for frame in range(1, frames + 2):
        beat = (frame - 1) * beats / frames
        phase = math.tau * beat
        sway = math.sin(phase / 2)
        bounce = .055 * (1 - math.cos(phase))
        mosi.location = (.20, -.32, bounce)
        mosi.rotation_euler = (0, .095 * sway, 0)
        mosi.keyframe_insert("location", frame=frame)
        mosi.keyframe_insert("rotation_euler", frame=frame)

        for index, side in enumerate((-1, 1)):
            lift = .14 * max(0, side * sway)**2
            reach = .11 * (1 + side * sway)
            for name in parts:
                part = parts[name][index]
                location, rotation = base[part.name]
                part.location = location.copy()
                part.rotation_euler = rotation.copy()
                if name in {"Leg", "Sneaker"}:
                    part.location.x += side * lift * .65
                    planted_height = location.z + lift
                    part.location.z = planted_height - bounce * (.5 if name == "Leg" else 1)
                elif name in {"Arm", "Glove"}:
                    part.location.x += side * reach
                    part.location.z += reach * (1 if name == "Arm" else 2.3)
                    part.rotation_euler.y += side * reach * 2
                else:
                    part.rotation_euler.z += side * .25 * math.sin(phase * 3)
                part.keyframe_insert("location", frame=frame)
                part.keyframe_insert("rotation_euler", frame=frame)
    scene.frame_set(1)
    scene.render.filepath = "//Mosi_Dance"
    print(f"Mosi dance ready at {BPM} BPM. Save As to keep the original scene.")

if __name__ == "__main__":
    make_dance()
