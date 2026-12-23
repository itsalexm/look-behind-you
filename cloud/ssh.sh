#!/bin/zsh
. ${0:A:h}/box.env; ssh -p $PORT -o LogLevel=ERROR -o ServerAliveInterval=20 root@$HOST "$@"
