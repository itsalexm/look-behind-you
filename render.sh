#!/bin/bash
# render.sh [scale%] [samples] [scenes] : renders the scenes on this computer into frames/. Finished scenes are skipped.
# 67 is 720p, 100 is 1080p, 133 is 1440p. Example, two scenes at 720p: ./render.sh 67 64 "b c"
set -e; cd "$(dirname "$0")"; P=${1:-67}; N=${2:-64}; W=${3:-"b c d e f g i j"}; B=${BLENDER:-blender}
[ -f blender/tex_start.png ] || { echo "Run 'npm run screens' first"; exit 1; }
go(){ (cd blender; "$B" -b --factory-startup --python go.py -- "$@" > /dev/null); if ! grep -q '^DONE' "blender/out/$1.log"; then tail -20 "blender/out/$1.log"; exit 1; fi; }
[ -f blender/thumb.png ] || { echo "one room, for the far wall"; go thumb i_rooms.py 0 0 1 100 128; }
while read -r script s a b step; do
  case " $W " in *" $s "*) ;; *) continue;; esac
  n=${s}_${a}; [ -f "frames/$s/.$n" ] && continue
  echo "scene $s, frames $a to $b"; go "$n" "$script" "$a" "$b" "$step" "$P" "$N"; mkdir -p "frames/$s"; mv blender/out/"$n"/*.jpg "frames/$s/"; touch "frames/$s/.$n"
done < cloud/jobs.txt
