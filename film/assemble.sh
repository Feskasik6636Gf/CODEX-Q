#!/bin/sh
# Run at the repository root. Keep the exact frame ranges through the final encode.
set -eu
ffmpeg -v error -y \
  -threads 2 -i film/arena.mp4 -threads 2 -i film/pickups.mp4 -threads 2 -i film/street.mp4 -i renders/minute.flac \
  -filter_complex "[0:v]split=2[b][e];[b]trim=end_frame=330,setpts=PTS-STARTPTS[start];[e]trim=start_frame=1020,setpts=PTS-STARTPTS[end];[start][1:v][end][2:v]concat=n=4:v=1:a=0,setpts=N/(30*TB)[v];[3:a]atrim=end_sample=2646000,asetpts=PTS-STARTPTS[a]" \
  -map "[v]" -map "[a]" -r 30 \
  -c:v libx264 -pix_fmt yuv420p -crf 17 -preset fast -threads 4 \
  -c:a aac -b:a 256k -ar 44100 -t 60 -movflags +faststart renders/Iskra-60s.mp4
