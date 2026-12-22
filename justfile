default:
  @just --list

# Link the skills into an agent's skills directory. -- PI/OpenAI
install $SKILLS_DIR:
  #!/bin/sh
  set -eu
  repo=$(pwd -P)
  mkdir -p "$SKILLS_DIR"
  for file in "$repo"/skills/*/SKILL.md; do
    dir=$(dirname "$file")
    name=$(basename "$dir")
    dest="$SKILLS_DIR/$name"
    if [ "$(cd "$dest" 2>/dev/null && pwd -P)" = "$dir" ]; then
      printf 'Already linked: %s\n' "$name"
      continue
    fi
    legacy="$repo/${name#ml-debug-}"
    if [ "$name" = ml-debug ]; then legacy=$repo; fi
    if [ -L "$dest" ] && [ "$(readlink "$dest")" = "$legacy" ]; then
      ln -sfn "$dir" "$dest"
    elif [ -e "$dest" ] || [ -L "$dest" ]; then
      printf 'Not replacing an existing path: %s\n' "$dest" >&2
      exit 1
    else
      ln -s "$dir" "$dest"
    fi
    printf 'Linked %s -> %s\n' "$dest" "$dir"
  done

parts-selftest:
  CUDA_VISIBLE_DEVICES= python3 skills/ml-debug-pinn/scripts/parts.py

# Check skill prose against banned terms in docs/JARGON.md.
jargon:
  python3 scripts/check_jargon.py

# Check all skill and reference Markdown files against docs/JARGON.md.
jargon-all:
  python3 scripts/check_jargon.py --all
