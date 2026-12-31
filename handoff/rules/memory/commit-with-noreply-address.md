---
name: commit-with-noreply-address
description: Commits in this public repository need the GitHub noreply address, or GitHub refuses the push
metadata:
  type: feedback
---

Commit with `git -c user.email=arunav-bhattacharya@users.noreply.github.com commit ...` (as `tools/ship.sh` does). The global git address is private, and GitHub refuses a push that has it ("push declined due to email privacy restrictions").

**Why:** five commits of `redo/film-sample` had the private address. On 2026-12-31 the owner said yes to a rewrite of these commits; the branch is pushed since then. That yes was for these five only: another rewrite of history needs a new yes.
**How to apply:** set the address in each commit command from the first commit on, and check `git log --format=%ae` before a push. See [[film-form-sample]].
