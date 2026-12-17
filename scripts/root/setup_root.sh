#!/usr/bin/env bash
# Fetch a KernelSU-compatible root driver and place it at drivers/kernelsu.
# Usage: bash scripts/root/setup_root.sh [rksu|ksun]
#
# rksu : RKSU (rksuorg/KernelSU) - multi-manager fork with non-GKI support
# ksun : KernelSU-Next legacy branch (KernelSU-Next/KernelSU-Next) - supports 4.19
#        with manual hooks
#
# The kernel tree already contains the manual-hook calls (fs/exec.c, fs/open.c,
# fs/stat.c, fs/read_write.c, kernel/reboot.c, drivers/input/input.c) and the
# Kconfig/Makefile entries for drivers/kernelsu. This script only supplies the
# driver source that was never committed to the fork.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
VARIANT="${1:-${KSU_VARIANT:-rksu}}"

case "$VARIANT" in
  rksu|RKSU)
    NAME="KernelSU"
    REPO="rksuorg/KernelSU"
    COMMIT="648e5988cf421172769f80ce07f86331b548c053"  # main, KSU_VERSION 32473
    ;;
  ksun|ksun-legacy|KernelSU-Next)
    NAME="KernelSU-Next"
    REPO="KernelSU-Next/KernelSU-Next"
    COMMIT="e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a"  # legacy branch
    ;;
  *)
    echo "Unknown variant: $VARIANT (use rksu or ksun)" >&2
    exit 2
    ;;
esac

SRC_DIR="$ROOT_DIR/$NAME"
DEST_LINK="$ROOT_DIR/drivers/kernelsu"

if [ ! -d "$SRC_DIR/.git" ]; then
    echo "[*] Cloning $REPO ..."
    rm -rf "$SRC_DIR"
    git init -q "$SRC_DIR"
    git -C "$SRC_DIR" remote add origin "https://github.com/$REPO.git"
    git -C "$SRC_DIR" fetch -q --tags origin "$COMMIT"
    git -C "$SRC_DIR" checkout -q FETCH_HEAD
else
    echo "[*] Using existing $SRC_DIR"
fi

if [ ! -d "$SRC_DIR/kernel" ]; then
    echo "[ERROR] $SRC_DIR/kernel not found" >&2
    exit 1
fi

rm -rf "$DEST_LINK"
ln -s "../$NAME/kernel" "$DEST_LINK"
echo "[+] Linked drivers/kernelsu -> ../$NAME/kernel"

# Make sure the kernel tree wires the driver into the build.
grep -q 'drivers/kernelsu/Kconfig' "$ROOT_DIR/drivers/Kconfig" || \
    sed -i '/^endmenu/i source "drivers/kernelsu/Kconfig"' "$ROOT_DIR/drivers/Kconfig"
grep -q 'kernelsu/' "$ROOT_DIR/drivers/Makefile" || \
    printf '\nobj-$(CONFIG_KSU) += kernelsu/\n' >> "$ROOT_DIR/drivers/Makefile"

if grep -q 'KSU_VERSION=' "$SRC_DIR/kernel/Makefile" 2>/dev/null; then
    grep -m1 'KSU_VERSION=' "$SRC_DIR/kernel/Makefile" | sed 's/^/[*] /'
fi
echo "[+] Root driver ready: $VARIANT @ $COMMIT"
