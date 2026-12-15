#!/bin/bash
set -eu
ulimit -v 786432
root=$(realpath "$1")
shift
exec bwrap --unshare-all --die-with-parent --new-session --cap-drop ALL \
 --ro-bind /usr /usr --symlink usr/lib /lib --symlink usr/lib64 /lib64 --symlink usr/bin /bin \
 --proc /proc --dev /dev --tmpfs /tmp --ro-bind "$root" /work --chdir /work --clearenv \
 --setenv HOME /tmp --setenv PATH /usr/bin:/bin python3 -B "$@"
