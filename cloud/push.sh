#!/bin/zsh
cd ${0:A:h}; . ./box.env; rsync -a --exclude=__pycache__ --exclude=out -e "ssh -p $PORT -o LogLevel=ERROR" ../blender/ worker.sh start.sh setup.sh jobs.txt root@$HOST:/root/p/
