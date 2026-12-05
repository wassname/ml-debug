#!/bin/sh
# Link every skill in this repository into an agent's skills directory.
#   ./install.sh ~/.claude/skills        (or ~/.agents/skills, ~/.pi/agent/skills, ...)
# Link skills/<name>/ without copying. Upgrade links made by the old installer. -- PI/OpenAI
set -eu
target=${1:?usage: ./install.sh <skills directory>}
repo=$(cd "$(dirname "$0")" && pwd -P)
mkdir -p "$target"
link() {  # link <source dir> <skill name>
    dest="$target/$2"
    if [ "$(cd "$target" && cd "$2" 2>/dev/null && pwd -P)" = "$1" ]; then echo "ok       $2"; return; fi
    legacy="$repo/${2#ml-debug-}"
    if [ "$2" = ml-debug ]; then legacy=$repo; fi
    if [ -L "$dest" ] && [ "$(readlink "$dest")" = "$legacy" ]; then
        ln -sfn "$1" "$dest"; echo "updated  $2 -> $1"; return
    fi
    if [ -e "$dest" ] || [ -L "$dest" ]; then echo "STOP: $dest exists and is not this repository's $2" >&2; exit 1; fi
    ln -s "$1" "$dest"; echo "linked   $2 -> $1"
}
for f in "$repo"/skills/*/SKILL.md; do
    dir=$(dirname "$f")
    link "$dir" "$(basename "$dir")"
done
