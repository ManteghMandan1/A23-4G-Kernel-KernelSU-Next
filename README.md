# Mantegh-Mandan Kernel (A23 4G)

Custom kernel for the **Samsung Galaxy A23 4G (SM-A235F/M/N, codenames `a23`, `a23nsxx`, `a23n`, `a23ub`, `a23xq`)** based on Linux **4.19.325** from [blxyzY/android_kernel_samsung_sm6225](https://github.com/blxyzY/android_kernel_samsung_sm6225), with **ReSukiSU v4.1.3** and **SUSFS** inline hooks (the original root driver of this kernel source).

The kernel name in Android settings is **`4.19.325-cip137-st21-Mantegh-Mandan`**.

Flashable zip for TWRP / custom recovery on devices with an unlocked bootloader.

## Compatibility

| | |
|:--|:--|
| Device | Galaxy A23 4G - SM-A235F/M/N (`a23`, `a23nsxx`, `a23n`, `a23ub`, `a23xq`) |
| Android | **Android 12, 13, 14, 15, 16 and 17** |
| Bootloader | Must be unlocked |
| Recovery | TWRP or another custom recovery to flash the zip |
| Kernel | 4.19.325-cip137-st21-Mantegh-Mandan |
| Root | ReSukiSU v4.1.3 + SUSFS inline hook (driver UAPI 2) |

> This is the original root driver of the blxyzY sm6225 kernel, restored so SUSFS works again.

> KernelSU-Next legacy does not include SUSFS, and its newest driver is not compatible with this kernel's SUSFS code. For this reason the SUSFS build uses the ReSukiSU driver that came with the kernel.

> Flash at your own risk. Unlocking the bootloader trips Knox and some Samsung apps stop working. Always keep a backup of your stock `boot` partition (and `dtbo` if you flash `dtbo.img`).

## Download

| File | Link |
|:--|:--|
| Flashable kernel zip (TWRP) | [Mantegh-Mandan-A23-4G-4.19.325.zip](https://github.com/ManteghMandan1/A23-4G-Kernel-KernelSU-Next/releases/download/Mantegh-Mandan-a23-4.19.325/Mantegh-Mandan-A23-4G-4.19.325.zip) |
| Standalone boot image (optional) | [boot.img](https://github.com/ManteghMandan1/A23-4G-Kernel-KernelSU-Next/releases/download/Mantegh-Mandan-a23-4.19.325/boot.img) |
| Patched DTBO (optional) | [dtbo.img](https://github.com/ManteghMandan1/A23-4G-Kernel-KernelSU-Next/releases/download/Mantegh-Mandan-a23-4.19.325/dtbo.img) |
| Checksums | [SHA256SUMS.txt](https://github.com/ManteghMandan1/A23-4G-Kernel-KernelSU-Next/releases/download/Mantegh-Mandan-a23-4.19.325/SHA256SUMS.txt) |
| Release page | [Mantegh-Mandan-a23-4.19.325](https://github.com/ManteghMandan1/A23-4G-Kernel-KernelSU-Next/releases/tag/Mantegh-Mandan-a23-4.19.325) |
| Manager APK (arm64) | [ReSukiSU_v4.2.0-rc3_35171-arm64-v8a-release.apk](https://github.com/Baka-SU/BakaSU/releases/download/v4.2.0-rc3/ReSukiSU_v4.2.0-rc3_35171-arm64-v8a-release.apk) |

The zip is built with [AnyKernel3](https://github.com/osm0sis/AnyKernel3). It keeps your existing ramdisk and device tree and writes **only** the `boot` partition. It checks the device name before flashing.

`boot.img` and `dtbo.img` are optional. Most users only need the zip. Flash `dtbo.img` only if you want the charging and thermal DTBO changes from the source kernel, and back up your stock `dtbo` partition first.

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

## Step 2 - Flash the zip in TWRP

1. Reboot to TWRP.
2. Tap **Install**, select `Mantegh-Mandan-A23-4G-4.19.325.zip`, then swipe to confirm.
3. Read the output. If the device check fails, stop and do not continue.
4. Tap **Reboot System**. The first boot can take a few minutes.

No data wipe is needed. The zip only replaces the kernel inside the `boot` partition.

Optional: to flash the standalone images instead, use **Install** > **Install Image**, select `boot.img` (and `dtbo.img` if you want), and pick the matching partition.

## Step 3 - Install the Manager

1. Download the **ReSukiSU (BakaSU) Manager v4.2.0-rc3** APK for arm64:
   [ReSukiSU_v4.2.0-rc3_35171-arm64-v8a-release.apk](https://github.com/Baka-SU/BakaSU/releases/download/v4.2.0-rc3/ReSukiSU_v4.2.0-rc3_35171-arm64-v8a-release.apk)
   (release page: [v4.2.0-rc3](https://github.com/Baka-SU/BakaSU/releases/tag/v4.2.0-rc3)).
2. Verify the file before installing:

   ```text
   SHA-256: 25657bc449439687608fffa04b4b586de90fc405e3dc6217bd997fc71ba0a0a1
   Size:    9,379,362 bytes
   ```

3. Install the APK and open it.

   ```sh
   adb install -r ReSukiSU_v4.2.0-rc3_35171-arm64-v8a-release.apk
   ```

4. The home screen should show **Working** with kernel version `4.19.325-cip137-st21-Mantegh-Mandan`.

The kernel enables multi-manager support (`CONFIG_KSU_MULTI_MANAGER_SUPPORT=y`), so managers such as KernelSU, KOWSU, MKSU, RKSU and SukiSU Ultra can also connect to this kernel. A KernelSU-Next Manager will not work because this driver uses the ReSukiSU UAPI (2), not the KernelSU-Next UAPI (5).

## Root check

After install, open the Manager and grant root to an app, or run:

```sh
adb shell su -c id
```

It should return `uid=0(root)`.

## SUSFS check

Open the Manager's SUSFS page, or run:

```sh
adb shell su -c ksu_susfs show version
```

It should print the SUSFS version and the enabled features (sus_path, sus_mount, sus_kstat, spoof_uname, hide symbols, spoof cmdline, open_redirect, sus_map).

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
- **Manager shows Not installed / Unsupported:** install a ReSukiSU-compatible manager (ReSukiSU/BakaSU, KOWSU, RKSU, MKSU or SukiSU). A KernelSU-Next Manager is not compatible with this driver.
- **Zip refuses to flash:** the device check failed. The zip is only for `a23`, `a23nsxx`, `a23n`, `a23ub` or `a23xq` (SM-A235F/M/N).

## Build from source

Builds run on GitHub Actions. The workflow downloads the Neutron Clang 26052026 toolchain, builds the kernel, packs the AnyKernel3 zip, `boot.img` and `dtbo.img`, uploads artifacts and updates the release.

- Open **Actions** > **Build kernel (Mantegh-Mandan + SUSFS)** > **Run workflow** on `main`.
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

- Kernel source: [blxyzY/android_kernel_samsung_sm6225](https://github.com/blxyzY/android_kernel_samsung_sm6225) `master` (Linux 4.19.325), which boots Android 12 to 17.
- Root driver restored to **ReSukiSU v4.1.3** with **SUSFS inline hook** (`drivers/kernelsu` from the source kernel), config from `arch/arm64/configs/fragments/root.config`.
- `CONFIG_LOCALVERSION="-Mantegh-Mandan"` in `arch/arm64/configs/a23_eur_open_defconfig` and in `build.py`.
- `build.py` renamed to Mantegh-Mandan outputs (`Mantegh-Mandan-A23-4G-4.19.325.zip`, `Mantegh-Mandan Kernel for Galaxy A23 4G (SM-A235F) - 4.19.325`).
- No other functional changes to the kernel source.

## Credits

- Kernel source: [blxyzY/android_kernel_samsung_sm6225](https://github.com/blxyzY/android_kernel_samsung_sm6225)
- Root driver: [BakaSU (ReSukiSU)](https://github.com/Baka-SU/BakaSU)
- SUSFS: [simonpunk/susfs4ksu](https://gitlab.com/simonpunk/susfs4ksu)
- Flashable zip: [osm0sis/AnyKernel3](https://github.com/osm0sis/AnyKernel3)

## License

The kernel source is licensed under GPL-2.0 (`COPYING`). ReSukiSU is licensed under GPL-2.0. SUSFS is licensed under GPL-2.0.
