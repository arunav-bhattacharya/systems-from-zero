#!/bin/bash
# handoff/scripts/commit.sh "message" path ...: commits these paths and pushes the branch handoff/systems-from-zero.
# It uses the public address (GitHub refuses a private one), takes in the work of the other side first, and stops at web/, sound, film and private text.
set -eo pipefail; cd "$(git rev-parse --show-toplevel)"; B=handoff/systems-from-zero; m=$1; shift; [ $# -gt 0 ] || { echo "name the paths"; exit 1; }
A=arunav-bhattacharya@users.noreply.github.com; git add -- "$@"
N=$(git diff --cached --name-only); [ -n "$N" ] || { echo "nothing to commit"; exit 0; }
if grep -qE '^web/' <<< "$N"; then echo "STOP: web/"; exit 1; fi
if grep -qiE '\.(wav|mp4|m4a)$' <<< "$N"; then echo "STOP: sound or film"; exit 1; fi
if git diff --cached -- . ':!handoff/scripts/commit.sh' | grep -aE '^\+' | grep -aqE '/(Users|home)/[a-z]+/|@gmail\.com|ghp_[A-Za-z0-9]{20}|BEGIN [A-Z ]*PRIVATE KEY'; then echo "STOP: private text or a path of a computer"; exit 1; fi
git -c user.name="Arunav Bhattacharya" -c user.email=$A commit -q -m "$m" -m "Co-Authored-By: ${CO_AUTHOR:-Claude <noreply@anthropic.com>}"
for k in 1 2 3; do
  git fetch -q origin "$B"; git -c user.name="Arunav Bhattacharya" -c user.email=$A rebase -q --autostash FETCH_HEAD || { git rebase --abort; echo "STOP: the other side changed the same lines. Look at it by hand"; exit 1; }
  if git push -q origin "HEAD:$B" 2> /dev/null; then git log -1 --format='%h %s'; exit 0; fi; sleep 2
done; echo "STOP: the push failed three times"; exit 1
