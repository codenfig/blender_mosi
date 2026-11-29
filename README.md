# Mosi and the Giant Mango

A 15-second vertical Blender scene for Little Wonders. Mosi braces against the mango, catches a ride, and lands by his burrow. The scene includes hand contact, planted feet, wingbeats, and a roll linked to the mango's travel distance.

## Open on a Mac

Open `Mosi_Animation_Starter.blend` in Blender. It was built with Blender 4.3.2 and requires no add-ons. Press Space over the 3D Viewport to preview, or use the timeline markers to jump between beats. Use Render → Render Animation to export a 1080 × 1920 H.264 MP4 beside the project. There is no embedded soundtrack.

## Rebuild from source

From the repository directory, assuming Blender is installed in Applications, run:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python build_mosi_starter.py
```

The script regenerates the scene and overwrites the starter file beside it. Keep a separate copy of any manual scene edits you want to preserve.

## Install optional Blender add-ons on macOS

Quit Blender and run this from the repository directory with Blender 4.2 or newer:

```sh
bash install_blender_addons.sh
```

This installs and enables Live Motion Path & Onion Skin from a pinned GitHub revision. To also install Light Painter and enable bundled Rigify, run:

```sh
bash install_blender_addons.sh --light-painter --rigify
```

Use `BLENDER_BIN` to point to the Blender executable if it is installed outside the default Applications path. Reopen Blender and check Preferences → Add-ons.

To also install Bone Dynamics for spring motion on armatures plus Sapling Tree Gen for trees and shrubs and A.N.T. Landscape for terrain, use:

```sh
bash install_blender_addons.sh --rigify --physics --nature
```

Bone Dynamics requires an armature to simulate a character part. After installing Sapling, use Add → Curve → Sapling Tree Gen. Use Add → Mesh → Landscape to create terrain. Blender Extensions supplies the packages for the installed Blender version. To install the nature tools without the physics tools, run `bash install_blender_addons.sh --nature`.

For dance retargeting and human character creation, run:

```sh
bash install_blender_addons.sh --rigify --dance --characters
```

Rokoko Studio Live transfers existing animation between compatible skeletal rigs. Mosi's current scene needs a fitted armature before retargeting. MPFB creates human characters and is optional for the mosquito scene.

### Automatic dance loop and BPM effects

1. Open the starter scene and use File → Save As to make a separate dance project.
2. In Scripting, open `make_mosi_dance.py` and click Run Script. This replaces the mango shot's character and prop motion and updates the frame range in the open copy. Change `BPM` in the script before running to match your song's tempo.
3. From the repository directory, run `bash install_blender_addons.sh --auto-dance` if you also want Beat Flipper Driver for BPM-based effects. The Mosi dance loop runs without that extension.
