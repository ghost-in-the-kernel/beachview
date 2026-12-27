#!/bin/sh
# Full quality in layers. sh full.sh WORKDIR [cameras]   (WIDE=150 PHONE=200 percent, SPP=72, DENSE=1; about 3 GB of memory). Stop and start it as you like: finished pieces are kept in WORKDIR/layers.
W=$1; PY=${PY:-python3}; cd "$(dirname "$0")"; mkdir -p "$W/layers"
one() { pct=${WIDE:-150}; case $1 in *-phone) pct=${PHONE:-200};; esac; flock /tmp/render.lock env STEPS_ALL=$2 $PY scene.py "$W" $1 $pct ${SPP:-72} dense=${DENSE:-1} threads=${THREADS:-2} full="$W/layers" 2>&1 | grep -E '^built|^piece|Error' | grep -v CUEW; }
for c in ${2:-home-wide about-wide pier-wide posts-wide kiosk-wide home-phone about-phone pier-phone posts-phone kiosk-phone}; do
  case $c in posts-*) for st in todo done half; do one $c $st; done;; *) one $c;; esac; date "+%T $c done"
done
