#!/bin/sh
# Each intermediate has one video track at the reference rate.
set -eu
set -- 475 580 359 386
i=1
for expected in "$@"; do
    part="film/red-$i.mp4"
    frames=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$part")
    if [ "$frames" != "$expected" ]; then
        echo "$part has $frames frames, expected $expected" >&2
        exit 1
    fi
    i=$((i+1))
done
ffmpeg -v error -y -f concat -safe 0 -i film/red-parts.txt -i renders/minute.flac \
    -map 0:v:0 -map 1:a:0 -c:v copy -af "atrim=end_sample=2646000,asetpts=PTS-STARTPTS" \
    -c:a aac -ar 44100 -b:a 256k -t 60 -movflags +faststart renders/Iskra-60s.mp4
