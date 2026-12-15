#!/bin/bash
set -eu
root=$(realpath "$1")
bin=${CODEX_BIN:-$(find "$HOME/.local/lib/node_modules/@openai/codex" -type f -name codex | head -1)}
home=/home/agent/.codex
args=()
if test -d "$root/.codex"; then args+=(--ro-bind "$(realpath "$root/.codex")" /project/.codex --ro-bind "$root/.codex/skills" "$home/skills"); else args+=(--ro-bind "$root/empty" "$home/skills"); fi
common=(-m gpt-5.6-luna -c 'model_reasoning_effort="low"' -c 'approval_policy="never"' -c 'features.multi_agent=false' -c 'project_doc_max_bytes=0')
if test "${3:-}" = compress; then common+=(--enable compress_skill_paths); fi
case "${2:-author}" in
  discover) execargs=("${common[@]}" app-server --listen stdio://) ;;
  prompt) execargs=("${common[@]}" debug prompt-input) ;;
  features) execargs=(features list) ;;
  author) execargs=(exec "${common[@]}" --ignore-rules --skip-git-repo-check --ephemeral --sandbox workspace-write --json -) ;;
  *) exit 2 ;;
esac
exec bwrap --die-with-parent --unshare-pid --unshare-ipc --unshare-uts --new-session \
 --ro-bind /usr /usr --ro-bind /etc /etc --symlink usr/lib /lib --symlink usr/lib64 /lib64 --symlink usr/bin /bin --proc /proc --dev /dev --tmpfs /tmp \
 --ro-bind "$(dirname "$bin")" /cli --bind "$root/work" /project/work \
 --dir "$home" --ro-bind "$CODEX_HOME/auth.json" "$home/auth.json" "${args[@]}" \
 --chdir /project/work --clearenv --setenv HOME /home/agent --setenv CODEX_HOME "$home" --setenv USER agent --setenv PATH /cli:/usr/bin:/bin --setenv HTTPS_PROXY "${HTTPS_PROXY:-}" --setenv HTTP_PROXY "${HTTP_PROXY:-}" --setenv NO_PROXY "${NO_PROXY:-}" --setenv LANG C.UTF-8 \
 /cli/codex "${execargs[@]}"
