#!/usr/bin/env bash
#
# Cut a dated GitHub release with fresh, verified PDFs. Invoked by `make release`.
#
# A release is a dated snapshot: its tag is today's date (v2026.07.11), and its notes say
# the facts are current as of that day. It refuses to run unless every gate passes and the
# working tree is committed and pushed, so a release can never carry unverified or unbuilt
# content, and its tag always points at a commit that exists on GitHub.
#
#   make release          cut the release
#   make release DRY=1    print what it would do, create nothing

set -euo pipefail
cd "$(dirname "$0")/.."

DRY=""
[ "${1:-}" = "--dry-run" ] && DRY=1

fail() { echo "release: $*" >&2; exit 1; }

# ── Preflight: the release must be reproducible from what is on GitHub ──────────────
command -v gh >/dev/null 2>&1 || fail "gh CLI not found — https://cli.github.com"
# `gh auth token` is the reliable probe: `gh auth status` exits nonzero on a mere
# token-scope warning even when the active account is fully logged in.
gh auth token >/dev/null 2>&1 || fail "gh not authenticated — run: gh auth login"
[ -z "$(git status --porcelain)" ] || fail "working tree is dirty — commit or stash first"
git merge-base --is-ancestor HEAD '@{upstream}' 2>/dev/null \
  || fail "HEAD is not pushed — run: git push"

# ── Gates, then build. Both are safe to re-run; build writes only to build/. ────────
make check
make build

# ── A date-stamped tag; a same-day re-release gets .1, .2, … ────────────────────────
base="v$(date +%Y.%m.%d)"
tag="$base"; n=1
while gh release view "$tag" >/dev/null 2>&1; do
  tag="${base}.${n}"; n=$((n + 1))
done

day="$(date +%e | tr -d ' ')"   # %e is portable (BSD and GNU); strip its leading space
human="${day} $(date '+%B %Y')"

wb="build/Estate-Kit-Workbook.pdf"
rb="build/Estate-Kit-Runbook.pdf"
cp build/workbook.pdf "$wb"
cp build/runbook.pdf "$rb"

read -r -d '' notes <<EOF || true
A printable estate handover kit for the Republic of Ireland, in two documents.

- **Workbook** — print and fill in at your own pace; it records where everything is kept.
- **Runbook** — for a bereaved family, giving the order in which things must be done.

Download a PDF below and print it. The \`.html\` files are the same content for reading on screen.

The facts in this snapshot are current as of ${human}. Each is listed with its source in [docs/SOURCES.md](https://github.com/donnchawp/estate-kit/blob/main/docs/SOURCES.md).
EOF

if [ -n "$DRY" ]; then
  echo "── dry run ──────────────────────────────────────"
  echo "tag:    $tag"
  echo "title:  Estate Kit — $human"
  echo "assets: $wb $rb build/workbook.html build/runbook.html"
  echo "notes:"
  echo "$notes" | sed 's/^/  /'
  rm -f "$wb" "$rb"
  exit 0
fi

gh release create "$tag" \
  "$wb" "$rb" build/workbook.html build/runbook.html \
  --title "Estate Kit — $human" \
  --notes "$notes"

rm -f "$wb" "$rb"
echo "released $tag"
