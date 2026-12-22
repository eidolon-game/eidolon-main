#!/bin/bash
# Paired Cycles sequences at 30 Hz. The final duplicate pose appears only in slow motion.
set -eu
frames=$1
for side in A B; do
    test -s "$frames/${side}054.png"
done
ffmpeg -v error -y -framerate 30 -i "$frames/A%03d.png" -framerate 30 -i "$frames/B%03d.png" \
    -filter_complex "
    [0:v]split[aa][ab];[1:v]split[ba][bb];
    [ab]crop=256:128:256:192,scale=768:384:flags=lanczos[ac];
    [bb]crop=256:128:256:192,scale=768:384:flags=lanczos[bc];
    [aa][ba]hstack=inputs=2[top];[ac][bc]hstack=inputs=2[bottom];
    [top][bottom]vstack=inputs=2,
    drawtext=font='DejaVu Sans':text='A   /   Originale':x=28:y=22:fontsize=24:fontcolor=white,
    drawtext=font='DejaVu Sans':text='B   /   Gola':x=796:y=22:fontsize=24:fontcolor=white,
    drawbox=x=767:y=0:w=2:h=ih:color=black:t=fill,split[fast][slow];
    [fast]trim=end_frame=54,setpts=PTS-STARTPTS[normal];
    [slow]loop=loop=3:size=1:start=54,setpts=4*(PTS-STARTPTS),trim=end=7.333333,
    drawtext=font='DejaVu Sans':text='0.25x':x=703:y=26:fontsize=18:fontcolor=white,
    fps=30[detail];
    [normal][detail]concat=n=2:v=1:a=0[v]" -map '[v]' -frames:v 274 -r 30 -an \
    -c:v libx264 -threads 3 -crf 16 -pix_fmt yuv420p -movflags +faststart proof/compare.mp4
ffprobe -v error -count_frames -select_streams v -show_entries stream=codec_name,width,height,nb_read_frames,duration proof/compare.mp4
