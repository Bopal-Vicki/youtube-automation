#!/bin/bash

# Check for two input arguments
if [ "$#" -ne 2 ]; then
  echo "failed"
  exit 1
fi

MUSIC="$1"
INPUT_PATH="$2"

# Extract the filename from the full path
FILENAME=$(basename "$INPUT_PATH")
BASENAME="${FILENAME%.*}"
OUTPUT_PATH="/root/boopalan/youtube/static/workspace/${BASENAME}.mp4"

# Construct and run the ffmpeg command silently
ffmpeg -loglevel error -y \
  -loop 1 -t 5 -i "$INPUT_PATH" \
  -f lavfi -t 5 -i color=black:s=1080x320 \
  -f lavfi -t 5 -i color=black:s=1080x1120 \
  -i "$MUSIC" \
  -filter_complex "[1:v]fade=t=out:st=1:d=1:alpha=1[topblk];[2:v]fade=t=out:st=1:d=1:alpha=1[botblk];[0:v][topblk]overlay=0:0[tmp];[tmp][botblk]overlay=0:801[v]" \
  -map "[v]" -map 3:a -c:v libx264 -c:a aac -pix_fmt yuv420p -shortest "$OUTPUT_PATH"

# Check if output file was created
if [ -f "$OUTPUT_PATH" ]; then
  echo "http://techdebt.lolodating.com:8008/static/workspace/${BASENAME}.mp4"
else
  echo "failed"
fi
