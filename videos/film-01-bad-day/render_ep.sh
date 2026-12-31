#!/bin/bash
# Рендер новых сцен второй серии: очередь заданий в 4 процесса; готовые кадры пропускаются (можно перезапускать).
cd "$(dirname "$0")"; export PY=${PY:-python3} RES=${RES:-720x1280} SPP=${SPP:-2}; mkdir -p out
[ -f out/frames/s1/00056.jpg ] || $PY -W ignore render.py s1 --times 2.35 --res $RES --spp $SPP
for job in e_r2:4 e_shop:4 e_cafe:4 e_r1:4 e_break:2 e_wake:2 e_end:2 e_dress:1 e_tea:1 e_ready:1 e_go:1 e_wash:1 e_book:1; do s=${job%:*}; n=${job#*:}; for k in $(seq 0 $((n-1))); do echo "$s $k/$n"; done; done |
  xargs -P ${N:-4} -n 2 bash -c '$PY -W ignore render.py $0 --part $1 --res $RES --spp $SPP --threads 1 > out/ep_$0_${1%/*}.log 2>&1 || echo "FAIL $0 $1"'
echo ГОТОВО
