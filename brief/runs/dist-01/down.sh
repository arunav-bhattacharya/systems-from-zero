#!/usr/bin/env bash
# Take away all containers, volumes and networks of this lesson, also those of the boxes.
cd "$(dirname "$0")"; for p in sfz-dist01 sfz-dist01-page; do docker compose -p $p -f ../../../labs/env/pay.yml --profile tools down -v; done
