#!/usr/bin/env bash
# Take away all that up.sh started.
for c in main copy_a copy_b help help_copy; do docker rm -fv sfz-repl03-$c; done; docker network rm sfz-repl03
