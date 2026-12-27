#!/bin/sh
# The rough stills. sh roughs.sh WORKDIR [cameras]   (THREADS=2, DENSE=.75; needs about 5 GB of memory). A picture that is there is not made again, so this can be stopped and started; delete a picture to make it anew.
W=$1; PY=${PY:-python3}; cd "$(dirname "$0")"; OUT=../pictures; mkdir -p "$OUT" "$W"
for c in ${2:-home-wide about-wide pier-wide posts-wide kiosk-wide home-phone about-phone pier-phone posts-phone kiosk-phone}; do
  pct=${WIDE:-125}; case $c in *-phone) pct=${PHONE:-200};; esac
  case $c in pier-*) n=projects;; posts-*) n=roadmap;; kiosk-*) n=get-the-coin;; *) n=${c%-*};; esac
  case $c in *-wide) n=$n-1280;; *) n=$n-390;; esac
  [ -s "$OUT/beachview-$n.png" ] && continue
  flock /tmp/render.lock $PY scene.py "$W" $c $pct ${SPP:-28} dense=${DENSE:-.75} threads=${THREADS:-2} tag=r_$c 2>&1 | grep -E '^built|^done|Error'
  mv "$W/r_$c.png" "$OUT/beachview-$n.png" && rm -f "$W/r_$c.exr"; date "+%T $n"
done
