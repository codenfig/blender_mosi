Sweet Life — Cast Interactions
==============================

The same lead performs with the salsa dancers during three ensemble cuts:
    0:12  Village Green — the lead waves and a dancer answers
    1:46  East Cottage Lane — a dancer greets the lead, who responds
    3:12  Upper Riverbank — the lead joins the salsa group

The 5,394-frame project includes the other village dance groups, grazing
animals, the responsive walk, and the original packed stereo recording.

Open Sweet_Life_Cast_Interactions.blend in Blender 4.3 or later. The existing
render script exports a 1080p MP4 with the original audio and karaoke lyrics.
Run it from this folder with FFmpeg built with libass and libx264:

    bash export_sweet_life.sh

Set FFMPEG_BIN or BLENDER_BIN to absolute paths when needed. The frame cache
is keyed to this project. Rerun the same command to resume an interrupted
master export.

Git checkout:

    bash sweet_life_interactions_git/assemble.sh project
    bash sweet_life_interactions_git/assemble.sh video

The second command rebuilds the rendered interaction reel from the Git parts.
The reel contains the three revised scenes with synced audio and lyrics.
To render the full timeline at 1080p, run:

    bash sweet_life_interactions_git/export_sweet_life.sh
