#!/usr/bin/env bash
# Development smoke probes only. Never use for untrusted submissions.
set -eu
work=$(realpath "$1")
task=$2
here=$(dirname "$(realpath "$0")")
args=()
case "$task" in
  STATE-*|FLOW-04) args+=(--ro-bind "$(go env GOROOT)" /go) ;;
esac
exec timeout -k 10 240 bwrap --unshare-all --die-with-parent --new-session --cap-drop ALL \
 --ro-bind /usr /usr --symlink usr/lib /lib --symlink usr/lib64 /lib64 --symlink usr/bin /bin \
 --proc /proc --dev /dev --tmpfs /tmp --ro-bind "$work" /w --chdir /w \
 --ro-bind "$(command -v node)" /node --ro-bind "$here/pressure.py" /pressure.py --ro-bind "$here/operational.py" /operational.py --ro-bind "$here/amendments.py" /amendments.py --ro-bind "$here/fieldwork.py" /fieldwork.py --ro-bind "$here/probes.py" /probes.py --ro-bind "$here/installer.py" /installer.py --ro-bind "$here/judgment.py" /judgment.py \
 "${args[@]}" --clearenv --setenv HOME /tmp --setenv PATH /go/bin:/usr/bin:/bin \
 --setenv GOTOOLCHAIN local --setenv GOPROXY off --setenv GOMAXPROCS 2 \
 --setenv GORACE atexit_sleep_ms=0 python3 -B /probes.py "$task"
