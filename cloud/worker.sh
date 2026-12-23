#!/bin/bash
cd /root/p; while read s n a b st; do
CUDA_VISIBLE_DEVICES=$3 /root/blender-5.3.1-linux-x64/blender -b --factory-startup -t $4 --python go.py -- ${n}_$1 $s $((a+$1*st)) $b $(($2*st)) $5 $6 > /dev/null 2>&1 < /dev/null
mkdir -p frames/$n; mv out/${n}_$1/*.jpg frames/$n/ 2>/dev/null; done < jobs.txt; touch done.$1
