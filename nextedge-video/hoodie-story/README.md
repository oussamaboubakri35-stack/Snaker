# NEXT EDGE: "7atta ena" (hoodie story)

A 23.7 second Instagram reel (1080 × 1920, 30 fps) cut from four phone clips of the client, on the client's music.

She buys a hoodie, he sees it ("Mnin jebtou?!"), he goes into the shop and, exactly on the drop (9.31 s), comes back out in the
same one. Then the lights of the shop go out one after the other, only the sign stays on ("W enti?"), and the badge rises in 3D.

- `edit.py`: the whole edit. Shots, camera moves, words and passages between shots are the tables at the top; times are counted in beats before and after the drop (129.2 BPM).
- `logo3d.py`: the badge in 3D (Blender, `pip install bpy`), built from `../assets/logo_vector.json`. Letters come out on the beat, the last hit is 4 beats after the start.
- `mask.py`: finds the hoodie in each frame, for the two moments where only the hoodie keeps its colour.
- The shop front is held still in clips 0268 and 0270 and their colours are matched, so at the drop only the man changes.
- The hoodie keeps its real burgundy: do not raise the colour in the highlight.
- The song ends at 17.66 s. The ending uses its own bars again (8 to 16 beats after the drop, muffled then open), so it stays in time. A post with the original sound of Instagram would lose this ending.

What makes the movement smooth: camera and time follow one curve through all their points (no stop at each point), blur is as long as
the way made in the frame, and words, halves and shots glide in and land softly. Clip 0270 is narrower than the reel in the night shot:
its missing edge is only visible once the shop is dark.

**The clips, the music and the finished video are not in this repository**, because it is public and real people are in them.

    python3 logo3d.py WORK_DIR/logo 60 12 0 1 136                          # about 20 minutes
    python3 edit.py FOOTAGE_DIR WORK_DIR out/nextedge_7atta_ena.mp4        # about 10 minutes; --encode to change only the sound
