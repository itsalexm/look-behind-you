#!/bin/zsh
# wait until every worker is done, bringing frames home as they finish
cd ${0:A:h}; for i in {1..120}; do ./pull.sh frames | tr '\n' ' '; echo; n=$(./ssh.sh 'ls /root/p/done.* 2>/dev/null | wc -l'); [[ $n -ge ${1:-16} ]] && break; sleep 45; done; ./pull.sh frames; ./ssh.sh 'grep -l FAILED /root/p/out/*.log'
