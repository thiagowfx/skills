claude_manifest := "plugins/thiagowfx/.claude-plugin/plugin.json"
pi_manifest := "package.json"
skills_dir := "plugins/thiagowfx/skills"

# List recipes
[group('info')]
default:
    @just --list

# Print the current plugin version
[group('info')]
version:
    @jq -r .version {{ claude_manifest }}

# List skill names and descriptions
[group('info')]
list-skills:
    #!/usr/bin/env bash
    set -euo pipefail
    cols=$(tput cols 2>/dev/null || echo 100)
    max=$(( cols > 40 ? cols - 28 : 72 ))
    for skill in "{{ skills_dir }}"/*/SKILL.md; do
      awk -v max="$max" '/^name:/{name=$2} /^description:/{
        $1=""; sub(/^ /, "")
        i = index($0, ". ")
        if (i) { j = index(substr($0, i + 2), "."); if (j) $0 = substr($0, 1, i + 1 + j) }
        if (length($0) > max) { $0 = substr($0, 1, max); sub(/ +[^ ]*$/, ""); $0 = $0 "…" }
        print name "\t" $0
        exit
      }' "$skill"
    done | sort | column -t -s $'\t'

alias list := list-skills

# Update installed thiagowfx integrations
[group('update')]
update: update-claude update-pi

alias upgrade := update

# Update installed thiagowfx Claude Code plugin (restart required to apply)
[group('update')]
update-claude:
    claude plugin marketplace update thiagowfx
    claude plugin update thiagowfx@thiagowfx

# Update installed thiagowfx pi package
[group('update')]
update-pi:
    pi update git:github.com/thiagowfx/skills

# Check skills with drskill
[group('check')]
doctor:
    #!/usr/bin/env bash
    set -euo pipefail
    tmp=$(mktemp -d)
    trap 'rm -rf -- "$tmp"' EXIT
    mkdir -p "$tmp/project/.claude/skills" "$tmp/home"
    for skill in "$PWD"/{{ skills_dir }}/*; do
      ln -s "$skill" "$tmp/project/.claude/skills/$(basename "$skill")"
    done
    uv_cache=$(uv cache dir)
    cd "$tmp/project"
    HOME="$tmp/home" UV_CACHE_DIR="$uv_cache" uvx drskill scan --ci --harness claude-code

# Bump the plugin version (level = major | minor | patch)
[group('release')]
bump level="patch":
    #!/usr/bin/env bash
    set -euo pipefail
    cur=$(jq -r .version {{ claude_manifest }})
    IFS=. read -r major minor patch <<<"$cur"
    case "{{ level }}" in
      major) major=$((major + 1)); minor=0; patch=0 ;;
      minor) minor=$((minor + 1)); patch=0 ;;
      patch) patch=$((patch + 1)) ;;
      *) echo "level must be major, minor, or patch" >&2; exit 1 ;;
    esac
    new="$major.$minor.$patch"
    tmp=$(mktemp)
    jq --arg v "$new" '.version = $v' {{ claude_manifest }} >"$tmp" && mv "$tmp" {{ claude_manifest }}
    tmp=$(mktemp)
    jq --arg v "$new" '.version = $v' {{ pi_manifest }} >"$tmp" && mv "$tmp" {{ pi_manifest }}
    echo "$cur -> $new"

alias release := bump

# Scaffold a third-party skill from upstream (e.g. `just vendor-skill mattpocock/skills handoff`)
[group('skills')]
vendor-skill pkg skill:
    #!/usr/bin/env bash
    set -euo pipefail
    dir="{{ skills_dir }}/{{ skill }}"
    if [[ -e "$dir" ]]; then echo "$dir already exists" >&2; exit 1; fi
    # Fetch into a tempfile and validate before creating the skill dir, so a failed or
    # redesigned upstream fetch never leaves a partial dir behind.
    # `skills use` prints a prompt preamble + the SKILL.md fenced block; extract the block.
    tmp=$(mktemp)
    npx -y skills@latest use "{{ pkg }}@{{ skill }}" \
      | sed -n '/^<SKILL.md>$/,/^<\/SKILL.md>$/p' \
      | sed '1d;$d' \
      > "$tmp"
    if [[ ! -s "$tmp" ]]; then echo "fetch produced empty SKILL.md" >&2; exit 1; fi
    mkdir -p "$dir"
    mv "$tmp" "$dir/SKILL.md"
    echo "Scaffolded $dir/SKILL.md from {{ pkg }}@{{ skill }}"
    echo
    echo "Manual steps remaining:"
    echo "  1. Add 'source:' to frontmatter: source: https://github.com/{{ pkg }} (<path>, <LICENSE> © <Author>)"
    echo "  2. Make body self-contained — drop refs to helper files / sibling skills not in this repo"
    echo "  3. README.md: add skills-table row + provenance paragraph mention"
    echo "  4. THIRD_PARTY.md: add bullet under the upstream's heading (+ license notice if new owner)"
    echo "  5. just bump"
