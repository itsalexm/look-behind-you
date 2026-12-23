#!/bin/zsh
# pull.sh <local dir>
cd ${0:A:h}; . ./box.env; mkdir -p ../$1; rsync -a -e "ssh -p $PORT -o LogLevel=ERROR" root@$HOST:/root/p/frames/ ../$1/; for d in ../$1/*/; do echo ${d:t} $(ls $d | wc -l); done
