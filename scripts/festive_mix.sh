#!/bin/sh
# Festive season reel: ElevenLabs bhangra track + flame whoosh + real sizzle from our clips.
set -e
V=output/builders_arms_festive_season_reel.mp4
OUT=output/builders_arms_festive_season_reel_with_music.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $V)
ffmpeg -y -v error -i $V -i audio/xmas_bhangra_elevenlabs.mp3 -i audio/flambe_whoosh.mp3 \
  -ss 0.3 -t 2.2 -i assets/IMG_0986.mp4 -ss 4.6 -t 2.9 -i assets/tandoori_panner_sizzle.mp4 -filter_complex "\
[1:a]atrim=0:$D,afade=t=out:st=$(echo "$D-0.8"|bc):d=0.8[m];\
[2:a]volume=0.9[w];\
[3:a]afade=t=in:d=0.25,afade=t=out:st=1.8:d=0.4,volume=0.45,adelay=7070|7070[s1];\
[4:a]afade=t=in:d=0.3,afade=t=out:st=2.5:d=0.4,volume=0.35,adelay=8800|8800[s2];\
[m][w][s1][s2]amix=inputs=4:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart $OUT
echo "-> $OUT"
