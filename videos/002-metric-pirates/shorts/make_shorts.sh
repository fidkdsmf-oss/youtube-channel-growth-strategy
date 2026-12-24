#!/bin/bash
# Vertical 1080x1920 Shorts cut from final.mp4: 16:9 frame fit to width, headline above, footer below.
set -e
SRC=../final.mp4
FB=/usr/share/fonts/opentype/inter/Inter-Black.otf
FR=/usr/share/fonts/opentype/inter/Inter-Bold.otf
make() { # name "headline1" "headline2" seg1 seg2 ...
  name=$1; h1=$2; h2=$3; shift 3
  inputs=""; fc=""; n=0
  for seg in "$@"; do
    s=${seg%-*}; e=${seg#*-}
    inputs="$inputs -ss $s -to $e -i $SRC"
    d=$(python3 -c "print($e-$s)")
    fc="$fc[$n:v]setpts=PTS-STARTPTS[v$n];[$n:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.08,afade=t=out:st=$(python3 -c "print(max(0,$d-0.12))"):d=0.12[a$n];"
    n=$((n+1))
  done
  cat=""; for i in $(seq 0 $((n-1))); do cat="$cat[v$i][a$i]"; done
  fc="$fc${cat}concat=n=$n:v=1:a=1[cv][ca];"
  fc="$fc[cv]scale=1080:608,pad=1080:1920:0:640:color=0xF2EADA,"
  fc="${fc}drawbox=x=0:y=0:w=1080:h=560:color=0x1E263A:t=fill,"
  fc="${fc}drawtext=fontfile=$FB:text='$h1':fontcolor=0xF5C21B:fontsize=92:x=(w-tw)/2:y=200,"
  fc="${fc}drawtext=fontfile=$FB:text='$h2':fontcolor=white:fontsize=92:x=(w-tw)/2:y=320,"
  fc="${fc}drawbox=x=0:y=1268:w=1080:h=8:color=0xC1202B:t=fill,"
  fc="${fc}drawtext=fontfile=$FR:text='Full story on the channel':fontcolor=0x1E263A:fontsize=48:x=(w-tw)/2:y=1420[ov]"
  ffmpeg -loglevel error -y $inputs -filter_complex "$fc" -map "[ov]" -map "[ca]" -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart $name.mp4
  ffprobe -v error -show_entries format=duration -of csv=p=0 $name.mp4 | xargs echo "$name duration:"
}
final() { ffmpeg -loglevel error -y -i $1.mp4 -i outro.mp4 -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart $1_final.mp4; ffprobe -v error -show_entries format=duration -of csv=p=0 $1_final.mp4 | xargs echo "$1_final:"; }
make s1_pirates "PIRATES STOLE" "AMERICA’S KILOGRAM" 10.0-15.6 85.9-124.1
make s2_myth "DID PIRATES" "STOP METRIC?" 124.6-138.8 139.3-154.0
make s3_twist "THE US IS" "SECRETLY METRIC" 170.6-188.4
make s4_mars "A UNIT MIX-UP" "LOST A SPACECRAFT" 202.3-219.1
make s5_decimal "10 INCHES" "IN A FOOT?" 52.7-63.9 64.4-79.7
make s6_holdouts "WHO STILL" "ISN’T METRIC?" 0-9.7 219.6-233.2
make s7_switch "WHY THE US" "NEVER SWITCHED" 154.5-170.1 188.9-201.8
for s in s1_pirates s2_myth s3_twist s4_mars s5_decimal s6_holdouts s7_switch; do final $s; done
