#!/usr/bin/env bash
# Fail when a SKILL.md frontmatter description exceeds the 1024-character limit
# enforced by skill loaders.
set -euo pipefail

fail=0
for f in "$@"; do
  desc=$(awk '
    /^---$/ { fm++; if (fm == 2) exit; next }
    fm == 1 && /^description: / { sub(/^description: /, ""); desc = $0; in_desc = 1; next }
    fm == 1 && in_desc && /^  +/ { sub(/^ +/, ""); desc = desc " " $0; next }
    fm == 1 && in_desc { exit }
    END { print desc }
  ' "$f")
  n=${#desc}
  if ((n > 1024)); then
    echo "$f: description is $n characters (max 1024)"
    fail=1
  fi
done
exit "$fail"
