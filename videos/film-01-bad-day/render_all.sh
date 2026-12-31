#!/bin/bash
# Полный рендер в N процессов. Сначала каждый второй кадр (черновик всего фильма), затем остальные.
# Готовые кадры пропускаются — можно прервать и запустить снова. Отдельные сцены: SCENES="s4 s8" ./render_all.sh
cd "$(dirname "$0")"; PY=${PY:-python3}; N=${N:-4}; RES=${RES:-1080x1920}; SPP=${SPP:-2}; SCENES=${SCENES:-s1 s2 s3 s4 s5 s6 s7 s8 s0}
worker() { for o in 0 1; do for s in $SCENES; do $PY -W ignore render.py $s --res $RES --spp $SPP --every 2 --offset $o --part $1/$N --threads 1 >> out/render_$1.log 2>&1; done; done; }
mkdir -p out; [ -f out/first.jpg ] || { $PY -W ignore render.py s1 --times 0 --out out/first && mv out/first/00000.jpg out/first.jpg; }   # картинка в книге
for k in $(seq 0 $((N-1))); do worker $k & done; wait; echo ГОТОВО >> out/render_0.log
