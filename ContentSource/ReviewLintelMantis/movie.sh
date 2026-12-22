#!/usr/bin/env bash
# No resampling of poses. Frame 57 is the terminal key at 0.95 seconds.
set -euo pipefail
a=$1
b=$2
out=$3
font=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
test -r "$font"
for i in $(seq -w 0 57); do
    test -r "$a/before_00.png"
    test -r "$b/after_$i.png"
done
ffmpeg -v error -nostdin -n -filter_complex_threads 2 \
    -loop 1 -framerate 60 -i "$a/before_00.png" -framerate 60 -i "$b/after_%02d.png" \
    -filter_complex "
    [0:v][1:v]hstack=inputs=2:shortest=1,pad=1280:452:0:46:color=0x10151E,
    drawtext=fontfile=$font:text='A   /   Catalogo PBR     ·     Statico':x=22:y=12:fontsize=21:fontcolor=0xD5DDE6,
    drawtext=fontfile=$font:text='B   /   Studio 18     ·     Preavviso':x=662:y=12:fontsize=21:fontcolor=0xFFD392,
    drawtext=fontfile=$font:text='Mantide d’architrave     /     GLB in Blender     ·     0,95 s':x=22:y=418:fontsize=19:fontcolor=0xBCCBDC,
    split=3[a][b][c];
    [a]tpad=start_mode=clone:start=24:stop_mode=clone:stop=26[a1];
    [b]tpad=start_mode=clone:start=24:stop_mode=clone:stop=26[b1];
    [c]setpts=4*PTS,fps=60:round=up,trim=end_frame=229,tpad=start_mode=clone:start=24:stop_mode=clone:stop=45[c1];
    [a1][b1][c1]concat=n=3:v=1:a=0,
    drawtext=fontfile=$font:text='1×    /    60 fps':x=w-tw-23:y=418:fontsize=19:fontcolor=white:enable='lt(n,216)',
    drawtext=fontfile=$font:text='0,25×    /    rallentato':x=w-tw-23:y=418:fontsize=19:fontcolor=white:enable='gte(n,216)'[movie]" \
    -map '[movie]' -an -r 60 -c:v libx264 -threads 4 -preset medium -crf 16 -pix_fmt yuv420p -movflags +faststart "$out"
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,duration,nb_frames "$out"
