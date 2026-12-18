# A23 4G Kernel (KernelSU-Next)

Custom kernel for the **Samsung Galaxy A23 4G (SM-A235F, codename `a23` / `a23nsxx`)** based on Linux **4.19.157-physwizz** with **KernelSU-Next legacy** (manual hook mode).

Flashable zip for TWRP / custom recovery on devices with an unlocked bootloader.

## Compatibility

| | |
|:--|:--|
| Device | Galaxy A23 4G - SM-A235F (`a23` / `a23nsxx`) |
| Android | **One UI 6 (Android 14) only** |
| Bootloader | Must be unlocked |
| Recovery | TWRP or another custom recovery to flash the zip |
| Kernel | 4.19.157-physwizz |
| Root | KernelSU-Next legacy, manual hooks, driver UAPI 5 |

> **Important:** This kernel boots One UI 6 (Android 14) only. It does **not** support Android 15, 16 or 17 (One UI 7/8) yet. Support for other Android versions may be added in later releases.

> Flash at your own risk. Unlocking the bootloader trips Knox and some Samsung apps stop working. Always keep a backup of your stock `boot` partition.

## Download

| File | Link |
|:--|:--|
| Flashable kernel zip | [KernelSU-Next-A23-4G-4.19.157.zip](https://github.com/ManteghMandan1/A23-4G-Kernel-KernelSU-Next/releases/download/ksun-a23-4.19.157/KernelSU-Next-A23-4G-4.19.157.zip) |
| Release page | [ksun-a23-4.19.157](https://github.com/ManteghMandan1/A23-4G-Kernel-KernelSU-Next/releases/tag/ksun-a23-4.19.157) |
| Manager APK | [KernelSU_Next_v3.4.2_33355-release.apk](https://github.com/KernelSU-Next/KernelSU-Next/releases/download/v3.4.2/KernelSU_Next_v3.4.2_33355-release.apk) |

The zip is built with [AnyKernel3](https://github.com/osm0sis/AnyKernel3). It keeps your existing ramdisk and device tree and writes **only** the `boot` partition. It checks that the device is `a23` or `a23nsxx` before flashing.

## Step 1 - Backup the stock boot partition

Do this once, **before** flashing any kernel.

1. Copy `KernelSU-Next-A23-4G-4.19.157.zip` to the phone's internal storage or SD card.
2. Reboot to TWRP (Power + Volume Up, or from a running system with `adb reboot recovery`).
3. Go to **Backup**, select **Boot** only, and swipe to back up.
4. Copy the backup folder (`/sdcard/TWRP/BACKUPS/...`) to a PC or cloud storage.

Alternative with ADB while in TWRP:

```sh
adb shell dd if=/dev/block/by-name/boot of=/sdcard/boot-stock.img
adb pull /sdcard/boot-stock.img
```

## Step 2 - Flash the zip in TWRP

1. Reboot to TWRP.
2. Tap **Install**, select `KernelSU-Next-A23-4G-4.19.157.zip`, then swipe to confirm.
3. Read the output. If the device check fails, stop and do not continue.
4. Tap **Reboot System**. The first boot can take a few minutes.

No data wipe is needed. The zip only replaces the kernel inside the `boot` partition.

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

4. The home screen should show **Working** with the kernel version `4.19.157-physwizz` and manual hooks. Driver UAPI is 5, the same as Manager v3.4.2 (33355-5), so no version warning should appear.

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

- **Phone does not boot:** restore the `Boot` backup from Step 1. The kernel is the stock physwizz source with only the KernelSU-Next manual hooks added.
- **Manager shows Unsupported / Not integrated:** install Manager v3.4.2, reboot once, then open the Manager again.
- **Manager shows a version warning:** make sure you use Manager v3.4.2 (UAPI 5), not an older or newer manager build.
- **Zip refuses to flash:** the device check failed. The zip is only for `a23` / `a23nsxx` (SM-A235F).

## Build from source

Builds run on GitHub Actions (Ubuntu 22.04, which has GNU make 4.3 for this kernel 4.19 tree).

- Open **Actions** > **Build kernel (KernelSU-Next legacy)** > **Run workflow** on `main`.
- The workflow builds the kernel, packages the AnyKernel3 zip, uploads artifacts and updates the release.

Local build:

```sh
sudo apt-get install -y bc bison flex libssl-dev cpio zip
bash scripts/root/setup_ksun.sh
bash build_kernel.sh
```

The prebuilt Clang 10 toolchain is already in the tree. The kernel image is written to `arch/arm64/boot/Image`.

## Changes from stock kernel

- KernelSU-Next legacy driver (manual hook mode) linked as `drivers/kernelsu`, pinned to legacy commit `465490a2` (UAPI 5).
- `CONFIG_KSU=y` and `CONFIG_KSU_MANUAL_HOOK=y` in `arch/arm64/configs/vendor/a23_eur_open_defconfig`.
- `scripts/gcc-wrapper.py` ported to Python 3 so the build works with the toolchain in this tree.
- `scripts/root/setup_ksun.sh` fetches the driver and applies a small compatibility fix for the missing `strscpy_pad` in this kernel.
- No other functional changes to the kernel.

## Credits

- Kernel source: [physwizz/A235-U-s4-s9](https://github.com/physwizz/A235-U-s4-s9)
- Root driver: [KernelSU-Next](https://github.com/KernelSU-Next/KernelSU-Next) (legacy branch)
- Flashable zip: [osm0sis/AnyKernel3](https://github.com/osm0sis/AnyKernel3)

## License

The kernel source is licensed under GPL-2.0 (`COPYING`). KernelSU-Next is licensed under GPL-2.0.
