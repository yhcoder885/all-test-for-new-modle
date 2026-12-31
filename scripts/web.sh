#!/bin/bash
# H.264 viewing copy for devices and 100 MiB upload limits.
set -euo pipefail
cd "$(dirname "$0")/.."
d="${FILM_OUT:-$PWD/out}"
mkdir -p "$d/web"
q="$d/web"
log="$q/passes"
# Read 4:4:4 from the final conform and copy the original AAC without re-encoding it.
video=(-hide_banner -nostdin -y -nostats -loglevel warning -threads 1 -filter_threads 1 -i "$d/Hollow-Weather-444.mkv")
encode=(-map 0:v:0 -c:v libx264 -preset slow -b:v 10170k -profile:v high -level:v 4.1
   -threads "${FILM_THREADS:-2}" -vf "scale=flags=lanczos+accurate_rnd+full_chroma_int:in_range=tv:out_range=tv:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p"
   -g 90 -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709
   -x264-params 'aq-mode=3:aq-strength=0.84:deblock=-1,-1:qcomp=0.70:bframes=5' -passlogfile "$log")
echo "$(date -u) first pass"
ffmpeg "${video[@]}" "${encode[@]}" -an -pass 1 -f null - 2>"$q/first.log"
echo "$(date -u) second pass"
ffmpeg "${video[@]}" -i "$d/Hollow-Weather.mp4" "${encode[@]}" -pass 2 -map 1:a:0 -c:a copy -movflags +faststart -video_track_timescale 30000 -metadata title="天低处 · Hollow Weather" "$q/playback.mp4" 2>"$q/second.log"
test "$(stat -c %s "$q/playback.mp4")" -le 104857600
mv "$q/playback.mp4" "$d/Hollow-Weather-Web.mp4"
stat -c '%s %n' "$d/Hollow-Weather-Web.mp4"
echo "$(date -u) web encode ready"
