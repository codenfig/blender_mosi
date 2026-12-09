Sweet Life — Village Buildings and Guests

Open Sweet_Life_Village_Characters.blend in Blender 4.3 or later.
The 5,394-frame timeline preserves the original song, existing walking
vocals, and dance edit. The new rigs and animations are baked into the
file, with editable bone animation and placement.

Village Green (0:12) — tea house and Amani
Riverside Meadow (0:58) — craft workshop and Baraka
Upper Riverbank (3:12) — guest cottage and Neema

Building Tools 1.0.13 produced the floorplans, floors, and slabs. Painted
shutters, planters, roofs, porches, and chimneys were detailed directly in
Blender. MPFB 2.0.18 generated the three Mixamo-compatible rigs. Rokoko
Studio Live 1.4.4 baked a distinct excerpt of the supplied salsa motion
onto each rig, with the clips fit to their scene windows.

To export the full 1080p lyric video at 24 fps, run this in the extracted
folder with an FFmpeg build that has libass and libx264:

    bash export_sweet_life.sh

From the Git checkout:
    bash sweet_life_village_characters_git/assemble.sh
    bash sweet_life_village_characters_git/export_sweet_life.sh
