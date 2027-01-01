#!/usr/bin/env bash
# The older demo of the page (XFetch, on a pretend clock). bash brief/runs/cache-06/extra.sh > brief/runs/cache-06/extra.log
cd "$(dirname "$0")/../../../labs" || exit 1
./gradlew -q :redis:demo -Pmain=sfz.cache.l06.demo.XFetchDemo 2>&1
echo "== the same in Kotlin"; ./gradlew -q :redis:demo -Pmain=sfz.cache.l06.demo.XFetchDemoKt 2>&1
