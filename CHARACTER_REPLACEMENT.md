# Replace low-poly characters in Tanzanian village scenes

The five village Blender scenes can use the eight supplied 3D models. The importer handles FBX, GLB and OBJ files, including nested ZIP archives.

## Install character archives

Create a **character_assets** folder in the repository root. Place these eight original ZIPs inside it, without renaming them:

- emma-watson-3d-model-free-to-use.zip
- sister-lingling-03.zip
- sister-lingling.zip
- remo-cartoon-character.zip
- molly-mc-gee.zip
- child-cartoon-free-3d-model(1).zip
- boy(2).zip
- boy-male-character.zip

**Model ZIPs are not in GitHub.** They are third-party character models; verify the licenses and redistribution/commercial permissions. The two Sister Lingling archives are different variants of the same character.

## Run in Blender 4.x

From the cloned repository on macOS or Linux:

    chmod +x run_character_replacement.sh
    ./run_character_replacement.sh --inspect
    ./run_character_replacement.sh

The first command reports identifiable old character objects without editing scenes. The second command imports the supplied characters, hides recognized low-poly characters in the new files, and saves the generated scenes in the **character_scenes/** folder. The five original Blender scene files are preserved.

Permanently delete recognized old character objects **from generated output files only**:

    ./run_character_replacement.sh --purge-lowpoly

Process one scene:

    ./run_character_replacement.sh --only Tanzanian_Village_House_Tour

Blender defaults to the executable on PATH or the Mac application path. Override with BLENDER_BIN=/full/path/to/blender.

## Which models appear in each scene

| Scene | New characters |
| --- | --- |
| Tanzanian_Highland_Village | Boy Male, Sister Lingling, Emma |
| Tanzanian_Village_Flyover | Remo, Cartoon Child, Boy (2) |
| Tanzanian_Village_High_Detail | Sister Lingling 03, Molly McGee, Boy Male |
| Tanzanian_Village_House_Tour | Emma, Sister Lingling, Molly McGee |
| Tanzanian_Village_Realism | Boy (2), Remo, Sister Lingling 03 |

The script tries to reuse positions of old characters, sizes models to a nominal height, preserves the imported skeletal hierarchy and packs textures when Blender can resolve them.

## Limitations and safety

- Buildings, landscape, cameras and lights are not deliberately changed.
- Old characters are recognized through object names or collections such as **Lowpoly Characters**, **Villagers**, **NPC** or **Character**. Unidentified objects named Cube.001 and similar are preserved rather than risk deleting buildings. If your old characters are unnamed, group them in a collection called **Lowpoly Characters** and run the script again.
- Characters fall back to preset locations near the scene origin when no old placements are recognized. Review positions in Blender and manually adjust terrain contact and collisions.
- Imported models do not automatically inherit animations from the low-poly rigs. Rig-specific retargeting and animation must be completed separately.
- Packed textures can make generated Blender files significantly larger.
- The script passes static Python review, but execution in Blender and visual rendering have not been verified here. Inspect the generated .blend files before using them in production.
