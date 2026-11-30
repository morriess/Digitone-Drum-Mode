#!/bin/sh
# Drum Mode as a module for Modwerk's Digitone base (OS 1.44), from the same source as the elekloader version.
# usage: modwerk/module/build.sh <stock OS 1.44 .syx> <Modwerk base .elemod with base-hooks 01-05> <out .syx>
# Needs m68k-linux-gnu-gcc and the pinned elekloader in .cache/elekloader (run ./build.sh once to fetch it).
# The .syx is for your own unit only: never share or commit it.
set -e
here=$(cd "$(dirname "$0")" && pwd)
export PYTHONPATH="$here/../../.cache/elekloader" ELEKLOADER_CROSS=${ELEKLOADER_CROSS:-m68k-linux-gnu-}
cd "$here"
python3 -m elekloader.sdk.build . --stock "$1"
python3 -m elekloader.lint out/drummode-*.elemod --stock "$1" --with "$2"
python3 -m elekloader.patch --stock "$1" --mod "$2" --mod out/drummode-*.elemod --out "$3" --version M110
