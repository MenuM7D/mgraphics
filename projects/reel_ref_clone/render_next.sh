#!/bin/bash
cd /downloads/mg/mgraphics/projects/reel_ref_clone
S=$(python3 -c "import glob,os;fs=[int(os.path.basename(f)[1:6]) for f in glob.glob('frames/f*.png')];print((max(fs)+1) if fs else 0)")
echo "start=$S have=$(ls frames/f*.png | wc -l)/2246"
CDP_PORT=9340 timeout 100 python3 render.py --html film8.html --dur 37.44 --fps 60 --out frames --env /downloads/work/vo7/vo7_env.json --keep --start $S 2>&1 | tail -2
echo "have=$(ls frames/f*.png | wc -l)/2246"
