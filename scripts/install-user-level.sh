#!/usr/bin/env sh
# Install the toolkit's user-level files. DRY RUN BY DEFAULT: prints what it would do, changes nothing.
#
#   install-user-level.sh                 show the plan (dry run)
#   install-user-level.sh --apply         do it
#
# Options:
#   --dry-run        show the plan only (the default)
#   --apply          perform the changes
#   --copy           copy files instead of symlinking (default: symlink, so toolkit edits go live)
#   --force          replace an existing, different target (old one is moved to <claude-dir>/agent-os/backups/<time>/)
#   --no-codex       do not also link skills into the Codex folder (~/.agents/skills)
#   --claude-dir D   Claude Code user folder (default: ~/.claude)
#   --codex-dir D    Codex skills folder    (default: ~/.agents/skills)
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
CLAUDE_DIR="${HOME}/.claude"
CODEX_DIR="${HOME}/.agents/skills"
APPLY=0; COPY=0; FORCE=0; CODEX=1; STAMP=$(date +%Y%m%d%H%M%S)

while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) APPLY=0 ;;
    --apply) APPLY=1 ;;
    --copy) COPY=1 ;;
    --force) FORCE=1 ;;
    --no-codex) CODEX=0 ;;
    --claude-dir) shift; CLAUDE_DIR="$1" ;;
    --codex-dir) shift; CODEX_DIR="$1" ;;
    -h|--help) sed -n '2,15p' "$0"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

[ "$APPLY" = 1 ] && echo "MODE: APPLY" || echo "MODE: DRY RUN (nothing will be changed; add --apply to install)"
echo "Source: $ROOT"
echo "Claude: $CLAUDE_DIR"
[ "$CODEX" = 1 ] && echo "Codex:  $CODEX_DIR (skills only)"
echo

same() { # source target -> 0 if target already equals source
  if [ -L "$2" ]; then [ "$(readlink "$2")" = "$1" ]; return; fi
  [ -e "$2" ] && diff -r "$1" "$2" >/dev/null 2>&1
}

place() { # source target
  src="$1"; dst="$2"
  if same "$src" "$dst"; then echo "ok       $dst (already installed)"; return; fi
  if [ -e "$dst" ] || [ -L "$dst" ]; then
    if [ "$FORCE" = 0 ]; then echo "SKIP     $dst exists and differs (use --force to replace; the old one is backed up under agent-os/backups)"; return; fi
    bak="$CLAUDE_DIR/agent-os/backups/$STAMP/$(printf %s "$dst" | tr '/:\\' '___')"
    echo "backup   $dst -> $bak"
    if [ "$APPLY" = 1 ]; then mkdir -p "$(dirname "$bak")"; mv "$dst" "$bak"; fi
  fi
  verb="link"; [ "$COPY" = 1 ] && verb="copy"
  echo "$verb     $src -> $dst"
  if [ "$APPLY" = 1 ]; then
    mkdir -p "$(dirname "$dst")"
    if [ "$COPY" = 1 ]; then cp -R "$src" "$dst"; else
      ln -s "$src" "$dst" 2>/dev/null || true
      [ -L "$dst" ] || { [ -e "$dst" ] || cp -R "$src" "$dst"; echo "note     symlinks unavailable here (Windows needs Developer Mode); installed a copy of $dst"; }
    fi
  fi
}

for f in "$ROOT"/user-level/agents/*.md; do
  place "$f" "$CLAUDE_DIR/agents/$(basename "$f")"
done
for d in "$ROOT"/user-level/skills/*/; do
  d="${d%/}"; n=$(basename "$d")
  place "$d" "$CLAUDE_DIR/skills/$n"
  [ "$CODEX" = 1 ] && place "$d" "$CODEX_DIR/$n"
done
place "$ROOT/templates" "$CLAUDE_DIR/agent-os/templates"

echo
[ "$APPLY" = 1 ] && echo "Done. Start a project with: claude --agent orchestrator" || echo "Dry run complete. Re-run with --apply to install."
