Sweet Life — New cast and salsa
================================

From the repository root, assemble and verify the project:
    bash sweet_life_salsa_git/assemble.sh

Open Sweet_Life_New_Cast_and_Salsa.blend in Blender 4.3 or later. The 5,394-frame
timeline includes the packed original recording, the existing animated village
and responsive route, and camera markers for each salsa insert.

Approximate salsa entrances:
  0:58   Riverside meadow
  1:46   East cottage lane
  3:12   Upper riverbank

The supplied Walking Left Turn FBX provides the new lead mesh, clothing, hair
and skeleton. The original responsive gait is retargeted onto that skeleton
throughout the song. The short supplied left-turn action is available in the
Blender Action Editor. The dancer uses the supplied salsa capture, retimed
locally to the song's percussion at each entrance.

Produce the 1080p, 24 fps H.264 music video with burned-in karaoke lyrics:
    bash sweet_life_salsa_git/export_sweet_life.sh

If needed, point the script to your working FFmpeg with libass and libx264:
    FFMPEG_BIN="/absolute/path/to/ffmpeg" bash sweet_life_salsa_git/export_sweet_life.sh

BLENDER_BIN can override the default Blender application path. If export
stops after rendering begins, rerun the same command to reuse saved frames.
The new project uses its own cache and needs several GB of free space.
