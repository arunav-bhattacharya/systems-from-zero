#!/bin/bash
# tools/preview.sh ["message"]: builds the site from the working folder and puts it on the preview address
#   https://sample-systems-from-zero.ai-arunav.workers.dev
# SFZ_REF=<commit> tools/preview.sh: builds from this commit (tools/relref.sh makes one in which unfinished lessons are as they are live).
# It never touches the live site: "wrangler versions upload" makes a version with an address of its own and sends no traffic to it.
# Search engines get "noindex" for the preview only: the header is added for the upload and taken out again.
set -eo pipefail
cd "$(dirname "$0")/.."
if [ -n "${SFZ_REF:-}" ]; then bash tools/cleanbuild.sh; else python3 site/build.py | tail -4; fi
python3 tools/filmcut.py
python3 tools/uploadcheck.py
mkdir -p build; cp web/_headers build/_headers.keep; trap 'cp build/_headers.keep web/_headers' EXIT
printf '\n/*\n  X-Robots-Tag: noindex\n' >> web/_headers
npx --yes wrangler versions upload --preview-alias sample --message "${1:-Preview}" 2>&1 | sed -E 's/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+/<mail>/g' | grep -E "Uploaded|Success|Preview|ERROR|error" || { echo "the upload failed"; exit 1; }
sleep 20   # the address can give the page from before for some seconds after the upload
