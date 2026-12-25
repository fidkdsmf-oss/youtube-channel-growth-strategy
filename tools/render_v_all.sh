#!/bin/bash
# Render a vertical Short in 4 parallel parts, then mix audio and mux: VIDEO_DIR -> VIDEO_DIR/final.mp4
set -e
D=$(cd "$1" && pwd); T=$(dirname "$0")
mkdir -p "$D/render/parts"
N=$(python "$T/render_v.py" "$D" frames 2>/dev/null)
Q=$(( (N+3)/4 ))
for i in 0 1 2 3; do
  S=$((i*Q)); E=$(( (i+1)*Q )); [ $E -gt $N ] && E=$N
  python "$T/render_v.py" "$D" part $S $E "$D/render/parts/p$i.mp4" 2>/dev/null &
done
wait
printf "file 'p0.mp4'\nfile 'p1.mp4'\nfile 'p2.mp4'\nfile 'p3.mp4'\n" > "$D/render/parts/list.txt"
ffmpeg -loglevel error -y -f concat -safe 0 -i "$D/render/parts/list.txt" -c copy "$D/render/video_noaudio.mp4"
python "$T/mix.py" "$D" >/dev/null
ffmpeg -loglevel error -y -i "$D/render/video_noaudio.mp4" -i "$D/audio/mix.wav" -af "loudnorm=I=-14:TP=-2:LRA=11" -ar 48000 \
  -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$D/final.mp4"
echo "DONE $D frames=$N"
