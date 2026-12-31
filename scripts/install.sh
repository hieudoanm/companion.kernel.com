#!/usr/bin/env bash
# Install Kernel Companion via curl: download the source and build locally.
#
#   curl -fsSL https://raw.githubusercontent.com/hieudoanm/companion.kernel.com/master/scripts/install.sh | sh
#
# Options (environment variables):
#   KERNEL_COMPANION_REF    git ref to install (default: master; use a tag or SHA)
#   KERNEL_COMPANION_REPO   repository URL (default: https://github.com/hieudoanm/companion.kernel.com)
#   KERNEL_COMPANION_MODE   install-local.sh mode (default: desktop; also dev, landing)
#
# Requires curl, tar, and uv (https://docs.astral.sh/uv/).
set -euo pipefail

REPO="${KERNEL_COMPANION_REPO:-https://github.com/hieudoanm/companion.kernel.com}"
REF="${KERNEL_COMPANION_REF:-master}"
MODE="${KERNEL_COMPANION_MODE:-desktop}"

log() { printf '\033[1;34m==>\033[0m %s\n' "$*"; }
die() { printf '\033[1;31merror:\033[0m %s\n' "$*" >&2; exit 1; }

for tool in curl tar uv; do
  command -v "$tool" >/dev/null 2>&1 ||
    die "$tool not found. Install uv first: curl -LsSf https://astral.sh/uv/install.sh | sh"
done

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

BASE="${REPO%.git}"
case "$BASE" in
  https://github.com/*) ARCHIVE="$BASE/archive/refs/heads/$REF.tar.gz" ;;
  *) die "unsupported repository URL: $REPO (expected https://github.com/...)" ;;
esac

if ! curl -fsSL -o /dev/null "$ARCHIVE" 2>/dev/null; then
  ARCHIVE="${BASE}/archive/refs/tags/$REF.tar.gz"
fi

log "Downloading $REPO @ $REF"
curl -fsSL "$ARCHIVE" -o "$TMP/src.tar.gz" || die "download failed: $ARCHIVE"
tar -xzf "$TMP/src.tar.gz" -C "$TMP"
SRC="$(find "$TMP" -mindepth 1 -maxdepth 1 -type d | head -1)"
[ -n "$SRC" ] || die "could not unpack archive"

log "Installing (this can take a few minutes)"
bash "$SRC/scripts/install-local.sh" "--$MODE"
