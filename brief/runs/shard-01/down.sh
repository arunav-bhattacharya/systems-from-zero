#!/usr/bin/env bash
# Take away all containers, volumes and the network of this lesson.
cd "$(dirname "$0")"; source lib.sh; down
