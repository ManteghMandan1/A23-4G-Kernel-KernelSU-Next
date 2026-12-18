# Mantegh-Mandan Kernel (Galaxy A23 4G)

Custom kernel for the **Samsung Galaxy A23 4G (SM-A235F/M/N, codenames `a23`, `a23nsxx`, `a23n`, `a23ub`, `a23xq`)**.

- **Kernel:** Linux **4.19.325** from [blxyzY/android_kernel_samsung_sm6225](https://github.com/blxyzY/android_kernel_samsung_sm6225) `master` (commit `fe812a02`, all upstream fixes included).
- **Root:** **KernelSU-Next legacy** (latest legacy branch, `v3.4.2` source line, version `33327`, UAPI 5) with **manual hooks**.
- **Hiding:** **SUSFS v2.1.0 (NON-GKI)** built into the kernel.
- **Kernel name in Android settings:** `4.19.325-cip137-st21-Mantegh-Mandan`.

The flashable zip is for TWRP or another custom recovery on devices with an unlocked bootloader. It keeps your existing ramdisk and device tree and writes only the `boot` partition.

## Compatibility

| | |
|:--|:--|
| Device | Galaxy A23 4G - SM-A235F/M/N (`a23`, `a23nsxx`, `a23n`, `a23ub`, `a23xq`) |
| Android | **Android 12, 13, 14, 15, 16 and 17** |
| Bootloader | Must be unlocked |
| Recovery | TWRP or another custom recovery to flash the zip |
| Kernel | `4.19.325-cip137-st21-Mantegh-Mandan` |
| Root driver | KernelSU-Next legacy, manual hooks, version `33327`, UAPI 5 |
| Manager | Official **KernelSU-Next Manager v3.4.2 (33355)** |
| SUSFS | `v2.1.0 (NON-GKI)` |

### Why KernelSU-Next works now

KernelSU-Next has two driver lines. The `dev` line is for GKI 2.0 kernels (5.10 and newer) and loads as an LKM. The `legacy` line is for older non-GKI kernels such as this 4.19.325 tree, and it is built into the kernel. This release uses the `legacy` line with the manual hook code (`CONFIG_KSU_MANUAL_HOOK=y`). Manual hooks are written directly in the kernel source, so no kprobes are needed.

The official KernelSU-Next Manager v3.4.2 expects kernel UAPI 5. The `legacy` branch later moved to UAPI 6, so this build includes the UAPI 5 fix and the manual `su` compatibility fix from the SM6225 reference work. The Manager therefore shows **Working / Manual / 33327-5** with no UAPI warning.

SUSFS is the in-tree v2.1.0 code from the blxyzY kernel source. KernelSU-Next itself does not include SUSFS for non-GKI kernels, so the SUSFS commands were connected to the KernelSU-Next supercall path. All SUSFS features are enabled:
`sus_path`, `sus_mount`, `sus_kstat`, `spoof_uname`, `hide KSU/SUSFS symbols`, `spoof cmdline`, `open_redirect`, `sus_map`, and AVC log spoofing.

> The old ReSukiSU manager is not needed. Do not use the deleted `ksun-a23-4.19.325` build; that build had no SUSFS.

> Flash at your own risk. Unlocking the bootloader trips Knox and some Samsung apps stop working. Always keep a backup of your stock `boot` partition (and `dtbo` if you flash `dtbo.img`).

## Download

| File | Size | SHA-256 |
|:--|--:|:--|
| [Mantegh-Mandan-A23-4G-4.19.325.zip](https://github.com/ManteghMandan1/A23-4G-Kernel-KernelSU-Next/releases/download/Mantegh-Mandan-a23-4.19.325-KernelSU-Next/Mantegh-Mandan-A23-4G-4.19.325.zip) - flashable kernel zip (TWRP) | 24,337,356 bytes | `3fa57e67cc25961adcce84ece9f1619418f4cd5e3d216261bac38dd224db7b7a` |
| [boot.img](https://github.com/ManteghMandan1/A23-4G-Kernel-KernelSU-Next/releases/download/Mantegh-Mandan-a23-4.19.325-KernelSU-Next/boot.img) - standalone boot image (optional) | 100,663,296 bytes | `ada903add1f4453f4d9cf3f3214adc0c1ef015e29e10c662d00f9f8ba87a0975` |
| [dtbo.img](https://github.com/ManteghMandan1/A23-4G-Kernel-KernelSU-Next/releases/download/Mantegh-Mandan-a23-4.19.325-KernelSU-Next/dtbo.img) - patched DTBO (optional) | 8,388,608 bytes | `10e10b9606973e14638575f65343ade447900f99253385c7be5d6703084112ae` |
| [SHA256SUMS.txt](https://github.com/ManteghMandan1/A23-4G-Kernel-KernelSU-Next/releases/download/Mantegh-Mandan-a23-4.19.325-KernelSU-Next/SHA256SUMS.txt) | 251 bytes | - |
| [Release page](https://github.com/ManteghMandan1/A23-4G-Kernel-KernelSU-Next/releases/tag/Mantegh-Mandan-a23-4.19.325-KernelSU-Next) | - | - |
| [KernelSU-Next Manager v3.4.2 (33355) APK](https://github.com/KernelSU-Next/KernelSU-Next/releases/download/v3.4.2/KernelSU_Next_v3.4.2_33355-release.apk) | 16,682,167 bytes | `774a5511f7034a4930e881114e202319cbdc34c5aaaa5c7c6b6d2902364e4c58` |

The zip is built with [AnyKernel3](https://github.com/osm0sis/AnyKernel3). It checks the device name before flashing and writes only the `boot` partition.

`boot.img` is optional; it is the same kernel for flashing with **Install Image** in TWRP. Flash `dtbo.img` only if you want the charging and thermal DTBO changes from the source kernel; back up your stock `dtbo` partition first.

## What is included

All fixes and features from blxyzY `master` (commit `fe812a02b375e2c63c4fd87984fa265b6ffbe223`) are included:

- 300Hz NO_HZ_IDLE battery-balanced profile and 90Hz GPU rendering boost.
- Adreno 610 GPU overclock capped at a stable 1114.8MHz.
- 25W direct step charging and thermal / charging limit tuning for SM-A235F.
- Genuine 5-entry SM-A235F patched DTBO (25W charging + thermal) and AVB-signed `boot.img` / `dtbo.img`.
- TCP BBR congestion control.
- SELinux hardening and timing side-channel fixes, including the latest `attr/current` timing fix.
- KernelSU-Next legacy driver with manual hooks and SUSFS v2.1.0.

## Step 1 - Backup the stock boot partition

Do this once, **before** flashing any kernel.

1. Copy `Mantegh-Mandan-A23-4G-4.19.325.zip` to the phone's internal storage or SD card.
2. Reboot to TWRP (Power + Volume Up, or from a running system with `adb reboot recovery`).
3. Go to **Backup**, select **Boot** (and **DTBO** if you plan to flash `dtbo.img`), and swipe to back up.
4. Copy the backup folder (`/sdcard/TWRP/BACKUPS/...`) to a PC or cloud storage.

Alternative with ADB while in TWRP:

```sh
adb shell dd if=/dev/block/by-name/boot of=/sdcard/boot-stock.img
adb pull /sdcard/boot-stock.img
```

## Step 2 - Flash the kernel

1. Reboot to TWRP.
2. Tap **Install**, select `Mantegh-Mandan-A23-4G-4.19.325.zip`, then swipe to confirm.
3. Read the output. If the device check fails, stop and do not continue.
4. Tap **Reboot System**. The first boot can take a few minutes.

No data wipe is needed. The zip only replaces the kernel inside the `boot` partition.

Optional: to flash the standalone images instead, use **Install** > **Install Image**, select `boot.img` (and `dtbo.img` if you want), and pick the matching partition.

## Step 3 - Install the KernelSU-Next Manager

1. Download **KernelSU-Next Manager v3.4.2** APK:
   [KernelSU_Next_v3.4.2_33355-release.apk](https://github.com/KernelSU-Next/KernelSU-Next/releases/download/v3.4.2/KernelSU_Next_v3.4.2_33355-release.apk)
   (release page: [v3.4.2](https://github.com/KernelSU-Next/KernelSU-Next/releases/tag/v3.4.2)).
   There is also a `spoofed` APK on the same release page. Use it only if you need a different package name.
2. Verify the file before installing:

   ```text
   SHA-256: 774a5511f7034a4930e881114e202319cbdc34c5aaaa5c7c6b6d2902364e4c58
   Size:    16,682,167 bytes
   ```

3. Install the APK and open it.

   ```sh
   adb install -r KernelSU_Next_v3.4.2_33355-release.apk
   ```

4. The Manager should show **Working**. Check the values:

   ```text
   Kernel version: 33327-5
   Hook mode:      Manual
   SuSFS:          Supported | v2.1.0 (NON-GKI)
   ```

5. If the Manager asks to update, it means a newer Manager version exists. The kernel does not need reflashing for a Manager update as long as the Manager keeps UAPI 5 support.

## Root check

Open the Manager and grant root to an app, or run:

```sh
adb shell su -c id
```

It should return `uid=0(root)`.

## SUSFS check

Open the Manager's SUSFS page, or run:

```sh
adb shell su -c ksu_susfs show version
adb shell su -c ksu_susfs show enabled_features
```

It should print `v2.1.0` and the enabled features (`sus_path`, `sus_mount`, `sus_kstat`, `spoof_uname`, `hide symbols`, `spoof cmdline`, `open_redirect`, `sus_map`).

## Rollback

If the phone does not boot, the boot animation loops, or you want the stock kernel:

1. Reboot to TWRP (Power + Volume Up).
2. Tap **Restore**, select your `Boot` backup, and swipe to restore.
3. Reboot the system.

Or flash your stock `boot.img` from the matching Samsung firmware:

- TWRP: **Install** > **Install Image** > select `boot.img` > **Boot**.
- Odin: use the stock AP firmware file in the **AP** slot.

Do not relock the bootloader.

## Troubleshooting

- **Phone does not boot:** restore the `Boot` backup from Step 1. If you flashed `dtbo.img`, also restore the `DTBO` backup.
- **Manager shows UAPI mismatch:** you installed an older or different manager. Use KernelSU-Next Manager v3.4.2 (UAPI 5).
- **Manager shows Not installed / Unsupported:** the kernel was not flashed, or you booted the other slot / stock boot image. Flash the zip again.
- **Zip refuses to flash:** the device check failed. The zip is only for `a23`, `a23nsxx`, `a23n`, `a23ub` or `a23xq` (SM-A235F/M/N).

## Build from source

Builds run on GitHub Actions. The workflow downloads the Neutron Clang 26052026 toolchain, builds the kernel, packs the AnyKernel3 zip, `boot.img` and `dtbo.img`, uploads artifacts and updates the release.

- Open **Actions** > **Build kernel (Mantegh-Mandan + KernelSU-Next + SUSFS)** > **Run workflow** on `main`.
- A push to `main` that changes kernel files also starts a build.

Local build:

```sh
sudo apt-get install -y bc bison build-essential ccache cpio flex \
  libelf-dev libssl-dev python3 wget zstd zip xz-utils \
  gcc-aarch64-linux-gnu gcc-arm-linux-gnueabi
git clone --depth=1 https://github.com/osm0sis/AnyKernel3.git AnyKernel3
python3 build.py --root --pack-boot --pack-dtbo --ak3 --clean
```

`build.py` downloads Neutron Clang automatically if `--clang-dir` is not given. Artifacts are written to `dist/`.

## Changes from the source kernel

- Kernel source: [blxyzY/android_kernel_samsung_sm6225](https://github.com/blxyzY/android_kernel_samsung_sm6225) `master` (Linux 4.19.325), unchanged except the items below.
- Root driver replaced: ReSukiSU v4.1.3 (`drivers/kernelsu`) was replaced with **KernelSU-Next legacy** (`e5f5ec99`, latest legacy branch) with manual hooks and version fallback `33327`.
- KernelSU-Next fixes from the SM6225 reference set (`6078HITHEDAY/tb128fu-kernelsu-next-reference`): manual `su` compatibility entry with process-context retry, UAPI 6 to 5 alignment for Manager v3.4.2, and SUSFS commands wired into the KernelSU-Next reboot supercall.
- Kernel manual hook call sites: `fs/exec.c`, `fs/open.c`, `fs/stat.c`, `fs/read_write.c`, `drivers/input/input.c`, `kernel/reboot.c`, plus `path_umount()` in `fs/namespace.c`. The old ReSukiSU static-key inline hooks were removed. Setuid is handled by the KernelSU-Next LSM `task_fix_setuid` hook, so the old hook in `kernel/sys.c` was removed.
- `arch/arm64/configs/fragments/root.config`: `CONFIG_KSU_MANUAL_HOOK=y`, `CONFIG_KSU_SUSFS=y` and all SUSFS options enabled.
- `CONFIG_LOCALVERSION="-Mantegh-Mandan"` in `arch/arm64/configs/a23_eur_open_defconfig` and in `build.py`.
- `build.py` renamed to Mantegh-Mandan outputs (`Mantegh-Mandan-A23-4G-4.19.325.zip`, kernel string `Mantegh-Mandan Kernel for Galaxy A23 4G (SM-A235F) - 4.19.325`).
- README and GitHub Actions workflow updated.

## Credits

- Kernel source: [blxyzY/android_kernel_samsung_sm6225](https://github.com/blxyzY/android_kernel_samsung_sm6225)
- Root driver: [KernelSU-Next](https://github.com/KernelSU-Next/KernelSU-Next)
- SUSFS: [simonpunk/susfs4ksu](https://gitlab.com/simonpunk/susfs4ksu)
- Non-GKI legacy SUSFS integration and manual hook fixes: [6078HITHEDAY/tb128fu-kernelsu-next-reference](https://github.com/6078HITHEDAY/tb128fu-kernelsu-next-reference)
- Flashable zip: [osm0sis/AnyKernel3](https://github.com/osm0sis/AnyKernel3)

## License

The kernel source is licensed under GPL-2.0 (`COPYING`). KernelSU-Next is licensed under GPL-3.0. SUSFS is licensed under GPL-2.0.
