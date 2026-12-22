#!/usr/bin/env bash
# Fetch the two non-vendored dependencies: the NGL build and a Piper voice.
set -euo pipefail
cd "$(dirname "$0")"
echo "1/2  NGL molecular renderer"
npm pack ngl@2.3.1 >/dev/null 2>&1
tar -xzf ngl-2.3.1.tgz package/dist/ngl.js -O > assets/ngl.js
rm -f ngl-2.3.1.tgz
echo "     -> assets/ngl.js ($(stat -c%s assets/ngl.js) bytes)"
echo "2/2  Piper voice (~100 MB, not vendored)"
echo "     curl -L -o voice.tar.gz \\"
echo "       https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-en-us-ryan-high.tar.gz"
echo "     tar -xzf voice.tar.gz -C voices/"
