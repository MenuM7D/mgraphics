#!/bin/bash
# Render film11 chunks in parallel groups. Same state file as render_film11.sh.
set -uo pipefail
DUR=${DUR:-36}; FPS=${FPS:-60}; CHUNK=${CHUNK:-180}; PAR=${PAR:-3}
HTML=${HTML:-film11.html}; AUDIO=${AUDIO:-/tmp/mix14.wav}; OUT=${OUT:-out/film11.mp4}
N=$((DUR*FPS)); FRAMES=frames11; STATE=out/chunks11.state
mkdir -p "$FRAMES" out; touch "$STATE"
chunk_sha(){ (cd "$FRAMES" && ls f*.png | awk -F'f' -v a="$1" -v b="$2" '{n=$NF+0; if(n>=a && n<b) print}' | sort | xargs sha256sum 2>/dev/null | sha256sum | cut -d' ' -f1); }
have_chunk(){ ls "$FRAMES"/f*.png 2>/dev/null | awk -F'f' -v a="$1" -v b="$2" '{n=$NF+0; if(n>=a && n<b) c++} END{print c+0}'; }
todo=()
for ((s=0; s<N; s+=CHUNK)); do
  e=$((s+CHUNK)); [ "$e" -gt "$N" ] && e=$N
  line=$(awk -F'\t' -v a="$s" -v b="$e" '$1==a && $2==b {print; exit}' "$STATE")
  if [ -n "$line" ]; then
    cnt=$(echo "$line" | cut -f3); sh=$(echo "$line" | cut -f4)
    if [ "$cnt" = "$((e-s))" ] && [ "$(have_chunk "$s" "$e")" = "$((e-s))" ] && [ "$sh" = "$(chunk_sha "$s" "$e")" ]; then
      echo "skip $s-$e"; continue
    fi
  fi
  todo+=("$s:$e")
done
if [ ${#todo[@]} -eq 0 ]; then echo "all chunks done"; else echo "to render: ${#todo[@]}"; fi
i=0
while [ $i -lt ${#todo[@]} ]; do
  pids=(); idx=0; ranges=()
  for ((k=i; k<i+PAR && k<${#todo[@]}; k++)); do
    r=${todo[$k]}; s=${r%%:*}; e=${r##*:}
    port=$((9333+idx))
    CDP_PORT=$port python3 render.py --html "$HTML" --dur "$DUR" --fps "$FPS" --start "$s" --end "$e" --out "/tmp/ch_$s" --env /downloads/work/vo7/env_voice.json >/tmp/ch_$s.log 2>&1 &
    pids+=($!); ranges+=("$r"); idx=$((idx+1))
  done
  for p in "${pids[@]}"; do wait "$p"; done
  for r in "${ranges[@]}"; do
    s=${r%%:*}; e=${r##*:}
    cp /tmp/ch_$s/*.png "$FRAMES"/ 2>/dev/null; rm -rf /tmp/ch_$s
    have=$(have_chunk "$s" "$e")
    if [ "$have" -ne "$((e-s))" ]; then echo "chunk $s-$e got $have"; else
      awk -F'\t' -v a="$s" -v b="$e" '!($1==a && $2==b)' "$STATE" > "$STATE.tmp" || true; mv "$STATE.tmp" "$STATE"
      printf '%s\t%s\t%s\t%s\n' "$s" "$e" "$have" "$(chunk_sha "$s" "$e")" >> "$STATE"
      echo "done $s-$e"
    fi
  done
  i=$((i+PAR))
done
