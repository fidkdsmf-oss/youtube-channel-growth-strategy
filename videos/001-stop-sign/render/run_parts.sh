#!/bin/bash
[ -n "$VENV" ] && . "$VENV/bin/activate"
cd "$(dirname "$0")/.." && mkdir -p render/parts
N=$(python -c "import json;print(int((json.load(open('audio/timeline.json'))['duration']+8)*30))")
Q=$(( (N+3)/4 ))
for i in 0 1 2 3; do
  S=$((i*Q)); E=$(( (i+1)*Q )); [ $E -gt $N ] && E=$N
  python ../../tools/render.py . part $S $E render/parts/p$i.mp4 2>/dev/null &
done
wait
printf "file 'p0.mp4'\nfile 'p1.mp4'\nfile 'p2.mp4'\nfile 'p3.mp4'\n" > render/parts/list.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i render/parts/list.txt -c copy render/video_noaudio.mp4
echo DONE $N
