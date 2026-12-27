#!/bin/sh
# The five full circles. sh round.sh WORKDIR [places]   (SIZE=8192 SPP=40 DENSE=1). Stop and start it as you like: finished pieces are kept in WORKDIR/round.
W=$1; PY=${PY:-python3}; cd "$(dirname "$0")"; mkdir -p "$W/round"
one() { [ -e "$W/round/.$1$2" ] && return; flock /tmp/render.lock env STEPS_ALL=$2 $PY scene.py "$W" $1-wide 100 ${SPP:-40} dense=${DENSE:-1} threads=${THREADS:-2} round=${SIZE:-8192} full="$W/round" 2>&1 | grep -E '^built|^piece|Error|line' | grep -v CUEW; case $2 in done|half) last=upper-$2;; *) last=map; [ $1 = pier ] && last=lamps;; esac; [ -s "$W/round/$1-$last.exr" ] && touch "$W/round/.$1$2"; }
for c in ${2:-home about pier posts kiosk}; do
  case $c in posts) for st in todo done half; do one $c $st; done;; *) one $c;; esac; date "+%T $c done"
done
