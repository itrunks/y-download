#!/bin/sh
set -eu
cd "$(dirname "$0")"
TEMP_SIGNED=$(mktemp './signed.XXXXXX.shortcut')
trap 'rm -f "$TEMP_SIGNED"' EXIT
shortcuts sign --mode anyone --input 'Y Download On Device.unsigned.shortcut' --output "$TEMP_SIGNED"
test -s "$TEMP_SIGNED"
mv "$TEMP_SIGNED" 'Y Download On Device.shortcut'
