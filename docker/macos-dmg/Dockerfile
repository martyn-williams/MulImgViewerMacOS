# syntax=docker/dockerfile:1
# Cross-platform Docker builder for MulImgViewerMacOS (Apple Silicon arm64 .app + .dmg).
# Works natively on both linux/amd64 and linux/arm64 (including Apple Silicon Docker Desktop).

FROM ubuntu:24.04

SHELL ["/bin/bash", "-euo", "pipefail", "-c"]

ARG APPLE_CODESIGN_VERSION=0.29.0
ARG LIBDMG_COMMIT=7ac55ec64c96f7800d9818ce64c79670e7f02b67

# Prefix must be >= len("/Applications/MulimgViewer.app/Contents/Resources/runtime") (57 bytes)
# so in-place Mach-O prefix relocation always fits without shifting binary offsets.
ENV OSX_ARM64_RUNTIME_PREFIX=/opt/mulimgviewer-macos-arm64-runtime-staging-prefix/osx-arm64-env \
    DMG_TOOLS_DIR=/opt/dmg-tools \
    DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
        bzip2 \
        ca-certificates \
        cmake \
        curl \
        g++ \
        gcc \
        git \
        hfsprogs \
        libbz2-dev \
        make \
        python3 \
        python3-numpy \
        python3-pil \
        zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

# 1. Build libdmg-hfsplus (dmg + hfsplus) and our single-pass HFS+ populator (hfs_populate)
COPY docker/macos-dmg/hfs_populate.c /tmp/hfs_populate.c
RUN mkdir -p "$DMG_TOOLS_DIR" \
    && git clone https://github.com/planetbeing/libdmg-hfsplus.git /tmp/libdmg-hfsplus \
    && git -C /tmp/libdmg-hfsplus checkout "$LIBDMG_COMMIT" \
    && cmake -S /tmp/libdmg-hfsplus -B /tmp/libdmg-hfsplus/build \
        -DCMAKE_BUILD_TYPE=Release \
        -DCMAKE_C_FLAGS="-Wno-implicit-function-declaration -Wno-int-conversion -Wno-incompatible-pointer-types" \
    && make -C /tmp/libdmg-hfsplus/build -j"$(nproc)" \
    && cp /tmp/libdmg-hfsplus/build/dmg/dmg "$DMG_TOOLS_DIR/dmg" \
    && cp /tmp/libdmg-hfsplus/build/hfs/hfsplus "$DMG_TOOLS_DIR/hfsplus" \
    && gcc -O2 /tmp/hfs_populate.c \
        -I/tmp/libdmg-hfsplus/includes \
        /tmp/libdmg-hfsplus/build/hfs/libhfs.a \
        /tmp/libdmg-hfsplus/build/common/libcommon.a \
        -lz \
        -o "$DMG_TOOLS_DIR/hfs_populate" \
    && ln -sf /sbin/mkfs.hfsplus "$DMG_TOOLS_DIR/mkfs.hfsplus" \
    && rm -rf /tmp/libdmg-hfsplus /tmp/hfs_populate.c

# 2. Install apple-codesign (rcodesign) for Apple Silicon ad-hoc Mach-O code signing
RUN ARCH="$(uname -m)"; \
    case "$ARCH" in \
        x86_64) RUST_ARCH="x86_64" ;; \
        aarch64|arm64) RUST_ARCH="aarch64" ;; \
        *) echo "Unsupported container arch: $ARCH" >&2; exit 1 ;; \
    esac; \
    curl -fsSL "https://github.com/indygreg/apple-platform-rs/releases/download/apple-codesign%2F${APPLE_CODESIGN_VERSION}/apple-codesign-${APPLE_CODESIGN_VERSION}-${RUST_ARCH}-unknown-linux-musl.tar.gz" \
        -o /tmp/rcodesign.tar.gz; \
    tar -xzf /tmp/rcodesign.tar.gz -C /tmp; \
    cp /tmp/apple-codesign-${APPLE_CODESIGN_VERSION}-${RUST_ARCH}-unknown-linux-musl/rcodesign "$DMG_TOOLS_DIR/rcodesign"; \
    chmod 755 "$DMG_TOOLS_DIR/rcodesign"; \
    rm -rf /tmp/rcodesign.tar.gz /tmp/apple-codesign-*

# 3. Install micromamba and cache the native Conda-Forge osx-arm64 runtime
RUN ARCH="$(uname -m)"; \
    case "$ARCH" in \
        x86_64) MAMBA_ARCH="linux-64" ;; \
        aarch64|arm64) MAMBA_ARCH="linux-aarch64" ;; \
        *) echo "Unsupported container arch: $ARCH" >&2; exit 1 ;; \
    esac; \
    curl -fsSL "https://micro.mamba.pm/api/micromamba/${MAMBA_ARCH}/latest" \
        | tar -xvj -C /usr/local/bin --strip-components=1 bin/micromamba

COPY environment.yml /tmp/environment.yml
RUN CONDA_OVERRIDE_OSX=15.0 micromamba create -y \
        --platform osx-arm64 \
        -p "$OSX_ARM64_RUNTIME_PREFIX" \
        -f /tmp/environment.yml \
        python.app \
    && micromamba clean -a -y \
    && rm -f /tmp/environment.yml

COPY docker/macos-dmg/entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod 755 /usr/local/bin/docker-entrypoint.sh

WORKDIR /workspace
ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
