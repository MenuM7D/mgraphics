#!/bin/bash
# Render film11 in resumable chunks.
# render.py clears its output dir on start and --end is exclusive, so every chunk
# renders into a temp dir and its frames are copied into frames11/.
# After each chunk a line is appended to out/chunks11.state: start<TAB>end<TAB>count<TAB>sha256.
# A rerun skips any chunk already recorded with the right frame count and hash, so a
# session that dies mid-film continues where it stopped.
set -euo pipefail
DUR=${DUR:-36}; FPS=${FPS:-60}; CHUNK=${CHUNK:-180}
HTML=${HTML:-film11.html}; AUDIO=${AUDIO:-/tmp/mix14.wav}; OUT=${OUT:-out/film11.mp4}
N=$((DUR*FPS)); FRAMES=frames11; STATE=out/chunks11.state
mkdir -p "$FRAMES" out; touch "$STATE"
chunk_sha(){ # sha of this chunk's frames only
  (cd "$FRAMES" && ls f*.png | awk -F'f' -v a="$1" -v b="$2" '{n=$NF+0; if(n>=a && n<b) print}' | sort | xargs sha256sum | sha256sum | cut -d' ' -f1)
}
for ((s=0; s<N; s+=CHUNK)); do
  e=$((s+CHUNK)); [ "$e" -gt "$N" ] && e=$N
  want=$((e-s))
  line=$(awk -F'\t' -v a="$s" -v b="$e" '$1==a && $2==b {print; exit}' "$STATE" || true)
  if [ -n "$line" ]; then
    cnt=$(echo "$line" | cut -f3); sh=$(echo "$line" | cut -f4)
    have=$(ls "$FRAMES"/f*.png 2>/dev/null | sed -n "1,\$p" | awk -v a="$s" -v b="$e" -F'f' '{n=$NF+0; if(n>=a && n<b) c++} END{print c+0}')
    if [ "$cnt" = "$want" ] && [ "$have" = "$want" ] && [ "$sh" = "$(chunk_sha "$s" "$e")" ]; then
      echo "chunk $s-$e already done, skipping"; continue
    fi
    echo "chunk $s-$e state mismatch, re-rendering"
  fi
  tmp=$(mktemp -d)
  python3 render.py --html "$HTML" --dur "$DUR" --fps "$FPS" --start "$s" --end "$e" --out "$tmp" --env /downloads/work/vo7/env_voice.json >/dev/null
  cp "$tmp"/*.png "$FRAMES"/; rm -rf "$tmp"
  have=$(ls "$FRAMES"/f*.png 2>/dev/null | awk -F'f' -v a="$s" -v b="$e" '{n=$NF+0; if(n>=a && n<b) c++} END{print c+0}')
  if [ "$have" -ne "$want" ]; then echo "chunk $s-$e got $have frames, wanted $want"; exit 1; fi
  awk -F'\t' -v a="$s" -v b="$e" '!($1==a && $2==b)' "$STATE" > "$STATE.tmp" || true
  mv "$STATE.tmp" "$STATE"
  printf '%s\t%s\t%s\t%s\n' "$s" "$e" "$have" "$(chunk_sha "$s" "$e")" >> "$STATE"
  echo "chunk $s-$e done"
done
got=$(ls "$FRAMES"/f*.png | wc -l)
if [ "$got" -ne "$N" ]; then echo "FRAME COUNT $got != $N"; exit 1; fi
# The only encode path: it pins -pix_fmt yuv420p -profile:v high on every segment and on the muxed file,
# and fails the build if ffprobe disagrees. See tools/encode_film.py.
python3 "$(dirname "$0")/../../tools/encode_film.py" --frames "$FRAMES" --audio "$AUDIO" --out "$OUT" \
  --fps "$FPS" --expect-duration "$DUR"
ls -l "$OUT" | awk '{print $5" bytes"}'
ffmpeg -hide_banner -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|LRA|Peak):" | head -3
