# Mosi and the Giant Mango

A 15-second vertical Blender starter scene for Little Wonders. It includes an editable 3D mosquito character, a rolling mango, a garden, lighting, and timeline markers.

## Open on a Mac

Clone the repository and open `Mosi_Animation_Starter.blend` in Blender. The project was built with Blender 4.3.2 and requires no add-ons. Press Space over the 3D Viewport to preview. Use Render → Render Animation to export a 1080 × 1920 H.264 MP4 beside the project.

## Rebuild from source

From the repository directory, assuming Blender is installed in Applications, run:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python build_mosi_starter.py
```

The script regenerates the starter scene from scratch and replaces the starter file beside the script. Use a separate working copy for manual edits you want to keep. The scene contains basic transform animation and has no soundtrack.
