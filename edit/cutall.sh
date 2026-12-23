#!/bin/zsh
# cutall.sh <frames dir> <height> <out.mp4> : cut.py in five parts at once, joined without re-encoding
P=${PYTHON:-python3}; E=${0:h}; K=5; T=$(mktemp -d); N=$(COUNT=1 $P $E/cut.py $1 $2 $T/n.mp4)
for ((i=0;i<K;i++)); do CACHE=8 CRF=${CRF:-15} PRESET=${PRESET:-medium} PART="$((N*i/K)) $((N*(i+1)/K))" $P $E/cut.py $1 $2 $T/$i.mp4 > $T/$i.txt 2>&1 & done; wait
cat $T/0.txt; for ((i=0;i<K;i++)); do echo "file '$T/$i.mp4'"; done > $T/l.txt; ffmpeg -v error -y -f concat -safe 0 -i $T/l.txt -c copy -movflags +faststart $3; cp $T/0-marks.json ${3:r}-marks.json; ffprobe -v error -count_packets -show_entries stream=width,height,nb_read_packets,duration,r_frame_rate -of csv=p=0 $3
