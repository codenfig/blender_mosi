Sweet Life — Village Upgrade
============================

The editable Blender project contains the full 5,394-frame edit at
1920 × 1080 and 24 fps. The original song remains packed into the scene.
Three new close two-shots frame the lead and a partner during their
greeting, response, and group salsa. The existing dance formations,
flowing water, and animated livestock remain on the timeline.

Two MPFB guests with different proportions and colors dance in Hillside
Meadow and Upstream Pasture. They use Blender-baked animation and
material-based outfits. The project also adds cottage planters, flowers,
and canopy sway. Blender was used for retargeting, set details and camera
animation. Full-timeline foot planting and clipping cleanup was not done.

Export the full song with the supplied karaoke overlays:
    bash export_sweet_life.sh

Set BLENDER_BIN and FFMPEG_BIN if needed. FFmpeg must support the ass filter
and libx264. The script keeps a project-specific frame cache so rerunning
can resume. The complete MP4 is not included in this package.

From the Git checkout, run:
    bash sweet_life_village_upgrade_git/assemble.sh
    bash sweet_life_village_upgrade_git/export_sweet_life.sh
