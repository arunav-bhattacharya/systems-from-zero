#!/bin/bash
# q.sh ID: write the film page into a folder of its own and print its first errors (about 8 seconds)
H=$(cd "$(dirname "$0")" && pwd); cd "$(git rev-parse --show-toplevel)"; export CV_WORK=build/films/q NODE_PATH=~/.cache/explainer-video/node_modules; rm -f build/films/q/deck.html
perl -e 'alarm 5; exec @ARGV' python3 build/engine/engine/cv.py videos/films/$1 build >/dev/null 2>&1; [ -f build/films/q/deck.html ] && perl -e 'alarm 30; exec @ARGV' node "$H/err.cjs" "$PWD/build/films/q/deck.html" || echo "no deck"
