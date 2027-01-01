#!/usr/bin/env bash
# Takes away the containers, the network and the volume of this test, and nothing else
cd "$(dirname "$0")"; source lib.sh; dc down -v
