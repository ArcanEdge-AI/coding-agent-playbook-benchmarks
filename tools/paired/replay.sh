#!/usr/bin/env bash
# Compare an installer regression test against the repair and the original implementation.
set -eu
work=$(realpath "$1")
original=$(realpath "$2")
testfile=$3
for version in repaired original; do
  overlay=()
  flags=()
  if [[ $version == original && $testfile == *install* && ${FAIL_FAST:-0} == 1 ]]; then flags=(-f); fi
  if [[ $version == original ]]; then
    overlay=(--ro-bind "$original" /w/install/install.py)
  fi
  echo "$version"
  status=0
  timeout -k 5 240 bwrap --unshare-all --die-with-parent --new-session --cap-drop ALL \
    --ro-bind /usr /usr --symlink usr/lib /lib --symlink usr/lib64 /lib64 --symlink usr/bin /bin \
    --proc /proc --dev /dev --tmpfs /tmp --ro-bind "$work" /w "${overlay[@]}" --chdir /w \
    --clearenv --setenv HOME /tmp --setenv PATH /usr/bin:/bin \
    python3 -B -m unittest discover "${flags[@]}" -s "$(dirname "$testfile")" -p "$(basename "$testfile")" -v || status=$?
  echo "exit $status"
done
