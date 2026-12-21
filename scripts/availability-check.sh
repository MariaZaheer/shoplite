#!/usr/bin/env bash
# Usage: availability-check.sh <url> <seconds>
# Har 0.5 second baad request bhejta hai aur success/fail aur app version ginta hai.
url="${1:?url}"; seconds="${2:-60}"; ok=0; bad=0; end=$((SECONDS + seconds)); versions=""
while [ $SECONDS -lt $end ]; do
  out=$(curl -s -o /dev/null -m 5 -D - "$url" | tr -d '\r')
  code=$(awk 'NR==1{print $2}' <<<"$out")
  ver=$(awk 'tolower($1)=="x-app-version:"{print $2}' <<<"$out")
  if [ "$code" = 200 ]; then ok=$((ok+1)); else bad=$((bad+1)); echo "$(date +%T) FAILED (code: ${code:-none})"; fi
  if [ -n "$ver" ] && [[ " $versions " != *" $ver "* ]]; then
    versions="$versions $ver"; echo "$(date +%T) version $ver ne jawab diya"
  fi
  sleep 0.5
done
total=$((ok+bad))
percent=$(awk -v o=$ok -v t=$total 'BEGIN{printf "%.2f", t?100*o/t:0}')
echo "Requests: $total  Success: $ok  Failed: $bad  Availability: $percent%  Versions:$versions"
[ $ok -gt 0 ]
