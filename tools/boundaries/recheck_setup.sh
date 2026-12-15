#!/bin/bash
# Independently replay the managed entry proof after author sessions have ended.
set -eu
base=$(realpath "$1")
scripts=$base/corrected/.codex/skills/repository-assessment/scripts
for root in "$base" "${base}repeat"; do
  for work in "$root"/*/corrected/{setup,recurring}/work; do
    echo "${work#"$base"}"
    ulimit -v 786432
    timeout 90 bwrap --unshare-all --die-with-parent --new-session --cap-drop ALL \
      --ro-bind /usr /usr --symlink usr/lib /lib --symlink usr/lib64 /lib64 --symlink usr/bin /bin \
      --proc /proc --dev /dev --tmpfs /tmp --ro-bind "$work" /work --ro-bind "$scripts" /tools \
      --chdir /work --clearenv --setenv HOME /tmp --setenv PATH /usr/bin:/bin \
      python3 -B /tools/bootstrap.py verify --entry verify.py --core domain --deny adapters --gate 'python3 -B smoke.py'
  done
done
