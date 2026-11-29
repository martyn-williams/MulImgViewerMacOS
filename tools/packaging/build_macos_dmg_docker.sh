#!/usr/bin/env bash
# Build MulimgViewer-macOS-arm64.dmg inside Docker by mounting the current repository.
#
# Usage:
#   ./tools/packaging/build_macos_dmg_docker.sh
#   ./tools/packaging/build_macos_dmg_docker.sh --rebuild-image
#   ./tools/packaging/build_macos_dmg_docker.sh --output dist/desktop/custom.dmg

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd -P)"
IMAGE_NAME="${MULIMGVIEWER_DMG_IMAGE:-mulimgviewer-macos-dmg-builder:latest}"
REBUILD_IMAGE=0
OUTPUT_PATH="dist/desktop/MulimgViewer-macOS-arm64.dmg"
EXTRA_ARGS=()

while [ $# -gt 0 ]; do
    case "$1" in
        --rebuild-image)
            REBUILD_IMAGE=1
            shift
            ;;
        --output)
            OUTPUT_PATH="$2"
            shift 2
            ;;
        -h|--help)
            cat <<'EOF'
Usage: build_macos_dmg_docker.sh [OPTIONS] [-- EXTRA_BUILDER_ARGS...]

Mounts the current repository into a self-contained Docker container and builds
a verified Apple Silicon (arm64) MulimgViewer.app + .dmg installer.

Options:
  --rebuild-image        Force rebuilding the Docker builder image (e.g. after updating environment.yml)
  --output <path>        Output DMG path relative to the repo root (default: dist/desktop/MulimgViewer-macOS-arm64.dmg)
  -h, --help             Show this help message
EOF
            exit 0
            ;;
        --)
            shift
            EXTRA_ARGS+=("$@")
            break
            ;;
        *)
            EXTRA_ARGS+=("$1")
            shift
            ;;
    esac
done

if ! command -v docker >/dev/null 2>&1; then
    echo "Error: docker is not installed or not in PATH." >&2
    exit 1
fi

if [ "$REBUILD_IMAGE" -eq 1 ] || ! docker image inspect "$IMAGE_NAME" >/dev/null 2>&1; then
    echo "Building Docker image $IMAGE_NAME (caches osx-arm64 runtime & DMG tools)..."
    docker build \
        -f "$REPO_ROOT/docker/macos-dmg/Dockerfile" \
        -t "$IMAGE_NAME" \
        "$REPO_ROOT"
fi

echo "Mounting $REPO_ROOT -> /workspace and building $OUTPUT_PATH..."
docker run --rm \
    -v "$REPO_ROOT:/workspace" \
    -e "HOST_UID=$(id -u)" \
    -e "HOST_GID=$(id -g)" \
    -e "OUTPUT_PATH=$OUTPUT_PATH" \
    "$IMAGE_NAME" \
    ${EXTRA_ARGS[@]+"${EXTRA_ARGS[@]}"}

echo "Done! Installer ready at: $REPO_ROOT/$OUTPUT_PATH"
