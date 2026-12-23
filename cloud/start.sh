#!/bin/bash
# start.sh <scale%> <samples> <per GPU> : jobs.txt lines are "script name first last step"; every process works through its share of the frames of every scene, finished frames are skipped
cd /root/p; mkdir -p out; G=$(nvidia-smi -L | wc -l); K=$((G*$3)); T=$(( $(nproc)/K )); [ $T -lt 4 ] && T=4; rm -f done.*
for ((i=0;i<K;i++)); do nohup bash worker.sh $i $K $((i%G)) $T $1 $2 > w$i.txt 2>&1 < /dev/null & done; echo "$K workers, $T threads each"
