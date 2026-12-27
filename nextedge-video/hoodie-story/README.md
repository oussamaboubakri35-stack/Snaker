# NEXT EDGE: "7atta ena" (hoodie story)

A 17.7 second Instagram reel (1080 × 1920, 30 fps) cut from four phone clips of the client, on the client's music.

She buys a hoodie, he sees it ("Mnin jebtou?!"), he goes into the shop and, exactly on the drop (9.31 s), comes back out in the same one.

- `edit.py`: the whole edit. Shots, camera moves, words and flashes are the tables at the top; times are counted in beats before and after the drop (129.2 BPM).
- `mask.py`: finds the hoodie in each frame, for the two moments where only the hoodie keeps its colour.
- The shop front is held still in clips 0268 and 0270 and their colours are matched, so at the drop only the man changes.
- The hoodie keeps its real burgundy: do not raise the colour in the highlight.

**The clips, the music and the finished video are not in this repository**, because it is public and real people are in them.

    python3 edit.py FOOTAGE_DIR WORK_DIR out/nextedge_7atta_ena.mp4        # about 2 minutes; --encode to change only the sound
