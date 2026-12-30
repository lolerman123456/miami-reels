#!/bin/bash
# fetch.sh BASE_URL : pull the finished video off the rented GPU as small parts, 8 at a time, each verified by checksum.
# Dec 29: tl-nyc53 rendered in 50 min but took 1 h 55 min to download (1 MB parts, one by one, restarted from zero on every cut).
set -u; U=$1; export U; mkdir -p parts
curl -s -m 60 --retry 5 -o parts.txt "$U/parts.txt"; curl -s -m 60 --retry 5 -o final.sha256 "$U/final.sha256"
[ -s parts.txt ] && [ -s final.sha256 ] || { echo "::error::no parts list"; exit 1; }
END=$(( $(date +%s) + 1500 )); export END   # Dec 30: a video is ~115 MB; not down in 25 min = bad line, the workflow rents another machine
one() { # name size sum
  for k in $(seq 1 60); do [ $(date +%s) -gt $END ] && break
    curl -s -m 45 --connect-timeout 8 -y 8 -Y 2000 -o "parts/$1" "$U/$1" || true
    [ "$(sha256sum "parts/$1" 2>/dev/null | cut -d' ' -f1)" = "$3" ] && { [ $k -gt 3 ] && echo "  $1 took $k tries"; return 0; }
    sleep 1
  done; echo "PART $1 FAILED"; return 1; }
export -f one
xargs -P 8 -L 1 bash -c 'one "$0" "$1" "$2"' < parts.txt || { echo "::error::download incomplete; NOT uploading"; exit 1; }
cut -d' ' -f1 parts.txt | sed 's#^#parts/#' | xargs cat > final.mp4
[ "$(sha256sum final.mp4 | cut -d' ' -f1)" = "$(cat final.sha256)" ] || { echo "::error::checksum mismatch; NOT uploading"; rm -f final.mp4; exit 1; }
echo "download verified: $(stat -c %s final.mp4) bytes, $(wc -l < parts.txt) parts"; rm -rf parts
