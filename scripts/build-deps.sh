#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
for tool in g++ make ffmpeg ffprobe python3; do
  command -v "$tool" >/dev/null || { echo "Missing $tool" >&2; exit 3; }
done
if [ -f /usr/include/embree4/rtcore.h ] || [ -f build/deps/usr/include/embree4/rtcore.h ]; then exit 0; fi
if test "$(uname -m)" != x86_64 || ! command -v dpkg-deb >/dev/null; then
  echo "Install the Embree 4 development package and adjust EMBREE_INC and EMBREE_LIB if necessary." >&2
  exit 4
fi
# The Debian image used for the film includes the versioned runtime only.
# Install its matching headers within this build directory without root.
test -n "$(ldconfig -p | grep libembree4.so.4)" || { echo "Install libembree4-4 first." >&2; exit 5; }
url='https://deb.debian.org/debian/pool/main/e/embree/libembree-dev_4.3.3+dfsg-1_amd64.deb'
sha='674a8b3d1a00612f46730da29f4cc146267b4917bbf0242113d0568429e78726'
mkdir -p build/deps
deb=build/deps/headers.deb
curl -fLsS --retry 3 "$url" -o "$deb"
echo "$sha  $deb" | sha256sum -c -
dpkg-deb -x "$deb" build/deps

