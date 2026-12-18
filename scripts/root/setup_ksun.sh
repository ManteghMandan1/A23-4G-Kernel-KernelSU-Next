#!/usr/bin/env bash
# Fetch the KernelSU-Next legacy driver (manual hook mode, supports 4.19)
# and link it into drivers/kernelsu.
#
# The kernel tree already has the manual-hook calls (fs/exec.c, fs/open.c,
# fs/stat.c, fs/read_write.c, kernel/reboot.c, drivers/input/input.c) and the
# Kconfig/Makefile entries for drivers/kernelsu.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
NAME="KernelSU-Next"
REPO="KernelSU-Next/KernelSU-Next"
# legacy branch, 2026-10-15
# Kernel UAPI 5, same as the official KernelSU-Next Manager v3.4.2 (33355-5).
COMMIT="465490a26667ba4cf00b3be975a7e28e53978829"
SRC_DIR="$ROOT_DIR/$NAME"
DEST_LINK="$ROOT_DIR/drivers/kernelsu"
DEFCONFIG="$ROOT_DIR/arch/arm64/configs/vendor/a23_eur_open_defconfig"

if [ ! -d "$SRC_DIR/.git" ]; then
    echo "[*] Fetching $REPO @ $COMMIT"
    rm -rf "$SRC_DIR"
    git init -q "$SRC_DIR"
    git -C "$SRC_DIR" remote add origin "https://github.com/$REPO.git"
    git -C "$SRC_DIR" fetch -q --tags origin "$COMMIT"
    git -C "$SRC_DIR" checkout -q FETCH_HEAD
fi

if [ ! -d "$SRC_DIR/kernel" ]; then
    echo "[ERROR] $SRC_DIR/kernel not found" >&2
    exit 1
fi

# KernelSU-Next legacy assumes strscpy_pad exists on >= 4.14.222, but this
# 4.19 Android tree does not have it. Fall back to the strscpy + memset path.
COMPAT_H="$SRC_DIR/kernel/compat/kernel_compat.h"
if [ -f "$COMPAT_H" ] && ! grep -q 'strscpy_pad' "$ROOT_DIR/include/linux/string.h" 2>/dev/null; then
    sed -i 's/#if LINUX_VERSION_CODE >= KERNEL_VERSION(4, 14, 222)/#if 0 \/* strscpy_pad missing in this kernel *\//' "$COMPAT_H"
    echo "[*] Patched strscpy_pad fallback in kernel_compat.h"
fi

rm -rf "$DEST_LINK"
ln -s "../$NAME/kernel" "$DEST_LINK"
echo "[+] drivers/kernelsu -> ../$NAME/kernel"

# Required KernelSU-Next options (already present in this tree).
grep -q '^CONFIG_KSU=y$' "$DEFCONFIG" || printf '\nCONFIG_KSU=y\n' >> "$DEFCONFIG"
grep -q '^CONFIG_KSU_MANUAL_HOOK=y$' "$DEFCONFIG" || printf 'CONFIG_KSU_MANUAL_HOOK=y\n' >> "$DEFCONFIG"

echo "[+] KernelSU-Next legacy driver ready"
