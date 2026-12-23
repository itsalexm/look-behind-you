#!/bin/zsh
# Deletes only the machine this film rented.
cd ${0:A:h}; . ./box.env; vastai destroy instance $ID -y && { echo "ran $(( ($(date +%s)-START)/60 )) min"; rm box.env; }
