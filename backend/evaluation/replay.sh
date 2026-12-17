#!/bin/sh
set -eu

case "${1-}" in
  baseline|judge|paired) procedure=$1; shift ;;
  *)
    printf '%s\n' 'Usage: npm --silent run eval:offline -- {baseline|judge|paired} [options]' >&2
    exit 2
    ;;
esac

if [ ! -x .venv/bin/python ]; then
  printf '%s\n' 'Offline replay needs backend/.venv/bin/python. Follow “Install the pinned dependencies” in README.md.' >&2
  exit 1
fi

unset GROQ_API_KEY
export HF_HUB_OFFLINE=1 LOCAL_LIVE_INFERENCE_ENABLED=false
export LANGSMITH_TRACING=false LANGCHAIN_TRACING_V2=false
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-2}"

revision=$(git rev-parse HEAD)
changes=$(git --no-optional-locks status --porcelain)
worktree=clean
if [ -n "$changes" ]; then
  worktree=modified
fi
printf 'Offline %s replay · checkout %s (%s)\n' "$procedure" "$revision" "$worktree" >&2
exec .venv/bin/python -B -m "evaluation.$procedure" "$@"
