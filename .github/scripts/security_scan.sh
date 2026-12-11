#!/bin/sh
set -eu

scan_secrets() {
  printf '## Secret scan\n\n'
  if ! base=$(git rev-parse --verify --end-of-options "$1^{commit}" 2>/dev/null) ||
     ! head=$(git rev-parse --verify --end-of-options "$2^{commit}" 2>/dev/null) ||
     [ "$(git rev-parse --is-shallow-repository)" != false ]; then
    printf 'Incomplete. Both commits and a full Git checkout are required.\n'
    return 2
  fi
  printf 'Tracked commit range `%s..%s`.\n\n' "$base" "$head"
  printf '[extend]\nuseDefault = true\n' > "$scratch/gitleaks.toml"

  # Publish a status only. Scanner diagnostics can contain untrusted patch text.
  result=0
  gitleaks git --log-opts="--no-ext-diff --no-textconv --diff-merges=first-parent $base..$head" \
    --config="$scratch/gitleaks.toml" --gitleaks-ignore-path=/dev/null --ignore-gitleaks-allow \
    --redact=100 --exit-code=23 --timeout=120 --no-banner . >/dev/null 2>&1 || result=$?
  case "$result" in
    0) printf 'Complete. No supported secret patterns detected.\n' ;;
    23) printf 'Findings detected. Review the range locally with redaction.\n'; return 1 ;;
    *) printf 'Incomplete. Gitleaks exited with status %s.\n' "$result"; return 2 ;;
  esac
}

scan_dependencies() {
  printf '\n## Dependency advisories\n\n'
  if ! head=$(git rev-parse --verify --end-of-options "$1^{commit}" 2>/dev/null); then
    printf 'Incomplete. The requested Git commit is unavailable.\n'
    return 2
  fi
  printf 'Tracked manifests at `%s`. Findings are advisory.\n' "$head"
  inputs='backend/requirements.txt backend/requirements-dev.txt backend/evaluation/requirements-langgraph.txt frontend/package-lock.json'
  incomplete=0
  for input in $inputs; do
    case "$(git ls-tree --format='%(objectmode)' "$head" -- "$input")" in
      100644|100755)
        mkdir -p "$scratch/$(dirname "$input")"
        git show "$head:$input" > "$scratch/$input"
        ;;
    esac
  done
  for input in $inputs; do
    printf '\n### `%s`\n\n' "$input"
    if [ ! -s "$scratch/$input" ]; then
      printf 'Incomplete. Expected a tracked, nonempty manifest.\n'
      incomplete=2
      continue
    fi
    format=requirements.txt
    if [ "$input" = frontend/package-lock.json ]; then
      format=package-lock.json
    fi
    result=0
    (
      cd "$scratch"
      osv-scanner scan source --no-resolve --all-vulns --config=/dev/null \
        --lockfile="$format:$input" --format=markdown --verbosity=error
    ) > "$scratch/osv.md" 2>/dev/null || result=$?
    case "$result" in
      0) printf 'Complete. No known advisories returned.\n' ;;
      1) printf 'Complete. Advisories found.\n\n'; cat "$scratch/osv.md" ;;
      *) printf 'Incomplete. OSV-Scanner exited with status %s.\n' "$result"; incomplete=2 ;;
    esac
  done
  return "$incomplete"
}

scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
case "${1:-}:$#" in
  secrets:3) scan_secrets "$2" "$3" ;;
  dependencies:2) scan_dependencies "$2" ;;
  *) printf 'Usage: %s secrets BASE HEAD | dependencies HEAD\n' "$0" >&2; exit 2 ;;
esac
