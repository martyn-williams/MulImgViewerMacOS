#!/usr/bin/env bash
set -euo pipefail

WORKSPACE="${WORKSPACE:-/workspace}"
RUNTIME_PREFIX="${OSX_ARM64_RUNTIME_PREFIX:-/opt/mulimgviewer-macos-arm64-runtime-staging-prefix/osx-arm64-env}"
TOOLS_DIR="${DMG_TOOLS_DIR:-/opt/dmg-tools}"
OUTPUT_REL="${OUTPUT_PATH:-dist/desktop/MulimgViewer-macOS-arm64.dmg}"

if [[ "$OUTPUT_REL" = /* ]]; then
    OUTPUT_ABS="$OUTPUT_REL"
else
    OUTPUT_ABS="$WORKSPACE/$OUTPUT_REL"
fi

if [ ! -f "$WORKSPACE/tools/packaging/build_macos_dmg.py" ]; then
    echo "Error: $WORKSPACE does not look like a MulImgViewerMacOS checkout." >&2
    echo "Mount the repository at /workspace, e.g.: docker run --rm -v \"\$(pwd):/workspace\" ..." >&2
    exit 1
fi

mkdir -p "$(dirname "$OUTPUT_ABS")"

python3 "$WORKSPACE/tools/packaging/build_macos_dmg.py" \
    --runtime-prefix "$RUNTIME_PREFIX" \
    --tools-dir "$TOOLS_DIR" \
    --output "$OUTPUT_ABS" \
    --verify \
    "$@"

if [ -n "${HOST_UID:-}" ] && [ -n "${HOST_GID:-}" ]; then
    chown "$HOST_UID:$HOST_GID" "$OUTPUT_ABS" "$(dirname "$OUTPUT_ABS")" 2>/dev/null || true
    if [ -d "$WORKSPACE/dist" ]; then
        chown "$HOST_UID:$HOST_GID" "$WORKSPACE/dist" 2>/dev/null || true
    fi
fi
