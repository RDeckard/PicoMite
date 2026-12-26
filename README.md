# PicoMite

Firmware source for **MMBasic** running on the Raspberry Pi RP2040 and RP2350 —
the PicoMite, WebMite, PicoMiteVGA and PicoMiteHDMI variants.

## PicoCalc builds

This fork adds standby and power-off on the PicoCalc. Use `CPU STANDBY`
to pause a session, then tap ON/OFF to resume. `OPTION AUTOSLEEP 300`
enables a five-minute idle timeout at the prompt, in EDIT and in FM.
`OPTION AUTOSLEEP OFF` disables it. Save your work before `CPU POWEROFF`.

With a compatible UF2 Loader installed, save your work, close all files
and enter `CPU BOOTLOADER` to open the SD menu once. Leave the card in
place. The command checks `B:/BOOT2040.UF2` (Pico 1) or `B:/BOOT2350.UF2`
(Pico 2 W), saves the display setting and restarts the Pico. Variables
are lost. Check the SD file if PicoMite reports an error. For USB BOOTSEL
use `UPDATE FIRMWARE`.

In this fork, [HELP](docs/HELP_File_Format.md) uses `B:/PicoMite/help.txt`
when present and falls back to `A:/help.txt`. The [File Manager](docs/FM_User_Manual.md)
reopens on the last selected file when it is still available.

[Build from source](#building) for your board.
Use `-DCOMPILE=PICO` on the RP2040. The `PICOCALC` target is for RP2350B
boards with 16 MB of flash and PSRAM.

**Pico 2 W (4 MB) with UF2 Loader v2.4.1** requires the 8 KiB loader and
4088 KiB App partition. Build in Release mode with
`-DCOMPILE=PICORP2350 -DPICOMITE_PICO2_W_UF2LOADER=ON`.
Back up `A:` before upgrading. Copy `PicoMite.uf2` to `pico2-apps/` on the SD
card, hold F1 at startup and select that file. Do not install this image
through USB BOOTSEL.

## SD menu builds

For a storage-aware UF2 Loader, use the packaged `PicoMite.uf2`. When building from source, run this from the repository root with your board, raw UF2 and the version in your build. Example for Pico 1:

```sh
python3 tools/package_sd.py pico build/PicoMite.uf2 PicoMite.uf2 8.00.00RC7-rd1b3
```

Copy the result to `pico1-apps/` on the SD. For Pico 2 W, use `pico2_w`, its own build and `pico2-apps/`. The menu uses the declaration in the packaged file to protect internal data when switching OS.


## Upstream releases

Pre-built `.uf2` binaries for every supported variant are attached to each
release — see **[Releases](https://github.com/UKTailwind/PicoMite/releases/latest)**.

**Using UF2 Loader on an RP2040? Back up `A:` before upgrading.**
If the upgrade reduces the size of `A:`, PicoMite may reformat it on first boot.

Download the file matching your board and configuration and copy it to the
Pico in BOOTSEL mode.

## Getting the source

Clone the repository (the per-chip build directories are not part of the
download — they are created automatically on the first build):

```
git clone https://github.com/RDeckard/PicoMite.git
cd PicoMite
```

`git pull` updates an existing clone. A GitHub "Download ZIP" also works for a
one-off, but a clone lets you pull later updates.

## Building

Builds use CMake (NMake Makefiles generator) with the arm-none-eabi GCC
toolchain and the Raspberry Pi Pico SDK.

### Prerequisites

- **Raspberry Pi Pico SDK v2.3.1** — used **unmodified**. The build relocates
  the SDK's GPIO interrupt dispatcher (`gpio_default_irq_handler`) into RAM
  automatically at link time (see below); no edit to the SDK's `gpio.c` is
  required.
- **arm-none-eabi GCC 13.3.1**
- **TinyUSB master at efab607b8 (patched)** — the USB-**host** driver fixes
  (fast USB flash-drive transfers, and reliable enumeration of several devices
  behind a hub) live in a patched TinyUSB tree kept in a **sibling directory**
  `../tinyusb-master` (next to this repo, not inside it) and selected by
  `PICO_TINYUSB_PATH` in [`CMakeLists.txt`](CMakeLists.txt). The Pico SDK's own
  bundled TinyUSB is **not** touched.

  Create the tree once, before the first build:

  ```
  tinyusb-patches/setup-tinyusb.sh      # Linux / macOS / Git Bash
  tinyusb-patches\setup-tinyusb.bat     # Windows
  ```

  This fetches TinyUSB master at efab607b8 into `../tinyusb-master` and applies
  the patches in [`tinyusb-patches/`](tinyusb-patches). See
  [`tinyusb-patches/README.md`](tinyusb-patches/README.md) for what each patch
  does, and the [`docs/usb-host-hardening.html`](docs/usb-host-hardening.html)
  guide for the host-driver fixes in depth.

> **GPIO interrupt latency:** PicoMite's GPIO interrupt callback must run from
> RAM for timing-critical features (IR, COUNT/FREQ, PS2). The SDK's shared
> dispatcher that calls it normally sits in flash. Rather than patch the SDK,
> the build renames that one function's section to `.time_critical.*` in the
> compiled object ([`cmake/relocate_gpio_irq_to_ram.cmake`](cmake/relocate_gpio_irq_to_ram.cmake)),
> which the SDK linker script already copies to RAM. A post-build check
> ([`cmake/assert_gpio_irq_in_ram.cmake`](cmake/assert_gpio_irq_in_ram.cmake))
> fails the build if it ever ends up in flash.

### Build

The helper script [`buildpicomite.bat`](buildpicomite.bat) drives the whole
matrix:

```
buildpicomite.bat            build every variant
buildpicomite.bat rp2040     all RP2040 variants
buildpicomite.bat rp2350     all RP2350 variants
buildpicomite.bat HDMIWEB    a single named variant
```

Each variant is selected with `-DCOMPILE=<variant>`, which forces the matching
`PICO_BOARD`. Built `.uf2` images are collected in the `uf2/` directory.

Valid `<variant>` names:

- **RP2040:** `PICO` &nbsp; `PICOMIN` &nbsp; `PICOUSB` &nbsp; `VGA` &nbsp; `VGAUSB` &nbsp; `WEB`
- **RP2350:** `PICORP2350` &nbsp; `PICOUSBRP2350` &nbsp; `VGARP2350` &nbsp; `VGAUSBRP2350` &nbsp; `WEBRP2350` &nbsp; `PICOBTRP2350` &nbsp; `PICOBTHRP2350` &nbsp; `HDMI` &nbsp; `HDMIUSB` &nbsp; `HDMIWEB`

(Variant names are case-insensitive on the command line.)

## Documentation

User manuals and per-feature guides live in [`docs/`](docs/), including the
main PicoMite user manual and the Advanced Graphics manual (GUI controls).
