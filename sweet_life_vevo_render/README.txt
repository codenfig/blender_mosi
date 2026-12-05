Sweet Life — 1080p lyric video master

Requires Blender 4.3 or newer, FFmpeg with libass and libx264, and the
Sweet_Life_Responsive_Walk.blend project from codenfig/blender_mosi.
The Blender project and the compressed video are separate deliverables.

On your Mac, pull the project and assemble the Blender file:

    cd "/Users/mac/Documents/Blenders/mosquito"
    git pull --ff-only origin main
    bash sweet_life_responsive_walk_git/assemble.sh project

From the repository directory, run:

    bash sweet_life_vevo_render/render_vevo.sh

If Blender is installed in a different location, set BLENDER_BIN to its
executable. If FFmpeg is missing and you use Homebrew, run brew install ffmpeg.

The renderer preserves the responsive scene's original render engine,
camera cuts, animation and packed song. It renders all 5,394 source frames
at 1920×1080 and 24 fps. Allow several gigabytes for the lossless frame cache
and master. Rerun the same command to resume after an interruption.
The final master appears beside the project as Sweet_Life_Vevo_1080p.mp4.

The cartoon captions were recreated from the published lyric cut.
Line changes were recovered at quarter-second resolution and karaoke
sweeps were rebuilt within each line. Review lyric sync before submission.

The MP4 targets 20 Mbps progressive H.264 with frame reordering disabled,
plus 44.1 kHz stereo AAC targeting 320 kbps. The script selects Apple AAC
with CBR when available. It prints the resulting stream details.
