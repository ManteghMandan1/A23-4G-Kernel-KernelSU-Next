# A23 4G Kernel (KernelSU-Next)

Custom kernel for the **Samsung Galaxy A23 4G (SM-A235F/M/N, codenames `a23`, `a23nsxx`, `a23n`, `a23ub`, `a23xq`)** based on Linux **4.19.325** from [blxyzY/android_kernel_samsung_sm6225](https://github.com/blxyzY/android_kernel_samsung_sm6225), with **KernelSU-Next legacy** (manual hook mode).

Flashable zip for TWRP / custom recovery on devices with an unlocked bootloader.

## Compatibility

| | |
|:--|:--|
| Device | Galaxy A23 4G - SM-A235F/M/N (`a23`, `a23nsxx`, `a23n`, `a23ub`, `a23xq`) |
| Android | **Android 12, 13, 14, 15, 16 and 17** |
| Bootloader | Must be unlocked |
| Recovery | TWRP or another custom recovery to flash the zip |
| Kernel | 4.19.325 + KernelSU-Next |
| Root | KernelSU-Next legacy, manual hooks, driver UAPI 5 |

> This kernel uses the blxyzY sm6225 source that boots Android 12 through Android 17. It has the same KernelSU-Next legacy root method as the previous build.

> Flash at your own risk. Unlocking the bootloader trips Knox and some Samsung apps stop working. Always keep a backup of your stock `boot` partition (and `dtbo` if you flash `dtbo.img`).

## Download

| File | Link |
|:--|:--|
| Flashable kernel zip (TWRP) | [KernelSU-Next-A23-4G-4.19.325.zip](https://github.com/ManteghMandan1/A23-4G-Kernel-KernelSU-Next/releases/download/ksun-a23-4.19.325/KernelSU-Next-A23-4G-4.19.325.zip) |
| Standalone boot image (optional) | [boot.img](https://github.com/ManteghMandan1/A23-4G-Kernel-KernelSU-Next/releases/download/ksun-a23-4.19.325/boot.img) |
| Patched DTBO (optional) | [dtbo.img](https://github.com/ManteghMandan1/A23-4G-Kernel-KernelSU-Next/releases/download/ksun-a23-4.19.325/dtbo.img) |
| Checksums | [SHA256SUMS.txt](https://github.com/ManteghMandan1/A23-4G-Kernel-KernelSU-Next/releases/download/ksun-a23-4.19.325/SHA256SUMS.txt) |
| Release page | [ksun-a23-4.19.325](https://github.com/ManteghMandan1/A23-4G-Kernel-KernelSU-Next/releases/tag/ksun-a23-4.19.325) |
| Manager APK | [KernelSU_Next_v3.4.2_33355-release.apk](https://github.com/KernelSU-Next/KernelSU-Next/releases/download/v3.4.2/KernelSU_Next_v3.4.2_33355-release.apk) |

The zip is built with [AnyKernel3](https://github.com/osm0sis/AnyKernel3). It keeps your existing ramdisk and device tree and writes **only** the `boot` partition. It checks the device name before flashing.

`boot.img` and `dtbo.img` are optional. Most users only need the zip. Flash `dtbo.img` only if you want the charging and thermal DTBO changes from the source kernel, and back up your stock `dtbo` partition first.

## Step 1 - Backup the stock boot partition

Do this once, **before** flashing any kernel.

1. Copy `KernelSU-Next-A23-4G-4.19.325.zip` to the phone's internal storage or SD card.
2. Reboot to TWRP (Power + Volume Up, or from a running system with `adb reboot recovery`).
3. Go to **Backup**, select **Boot** (and **DTBO** if you plan to flash `dtbo.img`), and swipe to back up.
4. Copy the backup folder (`/sdcard/TWRP/BACKUPS/...`) to a PC or cloud storage.

Alternative with ADB while in TWRP:

```sh
adb shell dd if=/dev/block/by-name/boot of=/sdcard/boot-stock.img
adb pull /sdcard/boot-stock.img
```

## Step 2 - Flash the zip in TWRP

1. Reboot to TWRP.
2. Tap **Install**, select `KernelSU-Next-A23-4G-4.19.325.zip`, then swipe to confirm.
3. Read the output. If the device check fails, stop and do not continue.
4. Tap **Reboot System**. The first boot can take a few minutes.

No data wipe is needed. The zip only replaces the kernel inside the `boot` partition.

Optional: to flash the standalone images instead, use **Install** > **Install Image**, select `boot.img` (and `dtbo.img` if you want), and pick the matching partition.

## Step 3 - Install the KernelSU-Next Manager

1. Download the official **KernelSU-Next Manager v3.4.2** APK:
   [KernelSU_Next_v3.4.2_33355-release.apk](https://github.com/KernelSU-Next/KernelSU-Next/releases/download/v3.4.2/KernelSU_Next_v3.4.2_33355-release.apk)
   (release page: [v3.4.2](https://github.com/KernelSU-Next/KernelSU-Next/releases/tag/v3.4.2)).
2. Verify the file before installing:

   ```text
   SHA-256: 774a5511f7034a4930e881114e202319cbdc34c5aaaa5c7c6b6d2902364e4c58
   Size:    16,682,167 bytes
   ```

3. Install the APK and open it.

   ```sh
   adb install -r KernelSU_Next_v3.4.2_33355-release.apk
   ```

4. The home screen should show **Working** with the kernel version `4.19.325-cip137-st21-KernelSU-Next` and manual hooks. Driver UAPI is 5, the same as Manager v3.4.2 (33355-5), so no version warning should appear.

Use the non-spoofed APK (`KernelSU_Next_v3.4.2_33355-release.apk`). The `-spoofed` variant is only for hiding the package name.

## Root check

After install, open the Manager and grant root to an app, or run:

```sh
adb shell su -c id
```

It should return `uid=0(root)`.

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
- **Manager shows Unsupported / Not integrated:** install Manager v3.4.2, reboot once, then open the Manager again.
- **Manager shows a version warning:** make sure you use Manager v3.4.2 (UAPI 5), not an older or newer manager build.
- **Zip refuses to flash:** the device check failed. The zip is only for `a23`, `a23nsxx`, `a23n`, `a23ub` or `a23xq` (SM-A235F/M/N).

## Build from source

Builds run on GitHub Actions. The workflow downloads the Neutron Clang 26052026 toolchain, fetches the KernelSU-Next legacy driver, builds the kernel, packs the AnyKernel3 zip, `boot.img` and `dtbo.img`, uploads artifacts and updates the release.

- Open **Actions** > **Build kernel (KernelSU-Next legacy)** > **Run workflow** on `main`.
- A push to `main` that changes kernel files also starts a build.

Local build:

```sh
sudo apt-get install -y bc bison build-essential ccache cpio flex \
  libelf-dev libssl-dev python3 wget zstd zip xz-utils \
  gcc-aarch64-linux-gnu gcc-arm-linux-gnueabi
git clone --depth=1 https://github.com/osm0sis/AnyKernel3.git AnyKernel3
bash scripts/root/setup_ksun.sh
python3 build.py --root --pack-boot --pack-dtbo --ak3 --clean
```

`build.py` downloads Neutron Clang automatically if `--clang-dir` is not given. Artifacts are written to `dist/`.

## Changes from the source kernel

- Kernel source replaced with [blxyzY/android_kernel_samsung_sm6225](https://github.com/blxyzY/android_kernel_samsung_sm6225) `master` (Linux 4.19.325), which boots Android 12 to 17.
- ReSukiSU/SUSFS driver removed. `drivers/kernelsu` now points to **KernelSU-Next legacy** (manual hook mode, pinned to commit `465490a2`, UAPI 5, compatible with Manager v3.4.2).
- Manual hook call sites added for KernelSU-Next in `fs/exec.c`, `fs/open.c`, `fs/stat.c`, `fs/read_write.c`, `kernel/reboot.c` and `drivers/input/input.c`.
- `path_umount` backport added to `fs/namespace.c` and `fs/internal.h` for KernelSU-Next.
- `CONFIG_KSU=y` and `CONFIG_KSU_MANUAL_HOOK=y` in `arch/arm64/configs/a23_eur_open_defconfig`; SUSFS options removed from the root config fragment.
- `scripts/root/setup_ksun.sh` fetches the KernelSU-Next driver at build time and applies a small compatibility fallback when `strscpy_pad` is missing.
- The performance, battery and charging changes of the source kernel are unchanged.

## Credits

- Kernel source: [blxyzY/android_kernel_samsung_sm6225](https://github.com/blxyzY/android_kernel_samsung_sm6225)
- Root driver: [KernelSU-Next](https://github.com/KernelSU-Next/KernelSU-Next) (legacy branch)
- Flashable zip: [osm0sis/AnyKernel3](https://github.com/osm0sis/AnyKernel3)

## License

The kernel source is licensed under GPL-2.0 (`COPYING`). KernelSU-Next is licensed under GPL-2.0.
