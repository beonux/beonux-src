#!/usr/bin/env bash
set -eu
mkdir -p build/manual
pandoc --standalone --toc --metadata lang=en-GB \
    --metadata pagetitle="Beonux Core user manual" \
    docs/USER-MANUAL.md -o build/manual/index.html
