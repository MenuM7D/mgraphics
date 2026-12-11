# pilot_20s

A 20 second pilot built on the measured reference sheet (youssef_aymanc reel, 576x1024, x1.875 to 1080x1920), not on
the cancelled film. Geometry comes from `layout.json`; `engine/layout.py --write` writes it into the beat between the
LAYOUT markers. `style.json` is the pilot's own law: three type sizes, the palette, the motion statistics of the sheet.

Beat 1 exists. Its still is `out/still-01.png`; the check frames live in `/tmp/lay` during work.

    python3 engine/layout.py projects/pilot_20s --write     fill the LAYOUT block from layout.json
    python3 engine/layout.py projects/pilot_20s --report    what resolves on the grid
    python3 gates/grid_gate.py projects/pilot_20s           measured boxes against the grid and the type scale
