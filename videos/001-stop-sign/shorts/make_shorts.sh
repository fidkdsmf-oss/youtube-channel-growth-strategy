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
#make short1_yellow "STOP SIGNS" "WERE YELLOW?!" 0-9.8 166.4-194.5 215.1-233.4
#make short2_octagon "WHY DOES IT" "HAVE 8 SIDES?" 0-4.5 94.1-135.8
#make short3_treaty "THE US NEVER" "SIGNED IT" 264.8-290.3
make short4_first "THE FIRST STOP SIGN" "WASN’T RED" 39.0-65.3
make short5_yield "A COP INVENTED" "THE YIELD SIGN" 244.1-264.8
make short6_night "BUILT FOR" "THE DARK" 135.8-166.4
make short7_roadtrip "A ROAD TRIP" "INVENTED THIS" 71.7-114.4
