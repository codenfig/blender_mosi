Sweet Life — Walking Vocals

Open Sweet_Life_Walking_Vocals.blend in Blender. The same lead animates
its mouth while walking and in its three staged interaction appearances.
The editable Sing shape keys are on the Ch07 body mesh. Their keyframes
use the 52 karaoke lines and phoneme estimates based on the lyrics.
No vocal track was changed. The timing is an approximation and can be
refined in the Shape Key Editor against the recording.

To render the complete 1080p video with its karaoke overlay, run
    bash export_sweet_life.sh
Use FFMPEG_BIN to point to an FFmpeg with ass and libx264 if needed.
The exporter keeps a dedicated frame cache and resumes on rerun.

From the Git checkout:
    bash sweet_life_walking_vocals_git/assemble.sh
    bash sweet_life_walking_vocals_git/export_sweet_life.sh
