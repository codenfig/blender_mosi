"""Render every source frame at 1080p and extract the packed song."""
import sys
from pathlib import Path

import bpy

output = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
frames = output / "frames"
frames.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
if (scene.frame_start, scene.frame_end, scene.render.fps, scene.render.fps_base) != (1, 5394, 24, 1):
    raise RuntimeError("Expected the 5,394-frame Sweet Life responsive project at 24 fps.")
if scene.render.engine != "BLENDER_WORKBENCH":
    raise RuntimeError("Expected the responsive project's Workbench render engine.")

editor = scene.sequence_editor
recording = next(strip.sound for strip in editor.sequences_all if strip.type == "SOUND")
if not recording.packed_file:
    raise RuntimeError("The responsive project should contain the original packed song.")
(output / "song.mp3").write_bytes(recording.packed_file.data)

scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.use_sequencer = False
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.compression = 15
for index in range(scene.frame_start, scene.frame_end + 1):
    frame = frames / f"{index:06d}.png"
    if frame.is_file():
        continue
    temporary = frames / f".{index:06d}.png"
    scene.frame_set(index)
    scene.render.filepath = str(temporary)
    bpy.ops.render.render(write_still=True)
    temporary.replace(frame)
    print(f"Rendered {index}/{scene.frame_end}", flush=True)
