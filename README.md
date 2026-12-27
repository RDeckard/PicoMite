# PicoMite

Firmware source for **MMBasic** running on the Raspberry Pi RP2040 and RP2350 —
the PicoMite, WebMite, PicoMiteVGA and PicoMiteHDMI variants.

## PicoCalc builds

These MMBasic builds are for PicoCalcs with a [compatible UF2 Loader](https://github.com/RDeckard/uf2loader) and
an SD menu that reads PCVOL1 storage declarations. Choose the row for
your Pico module. If you have only the source, [build and package the UF2](#sd-menu-builds)
before copying anything to the card.

| Module | Menu at the SD root | Folder for the packaged UF2 |
| --- | --- | --- |
| Pico 1 (RP2040, 2 MiB) | `BOOT2040.UF2` | `pico1-apps/` |
| Pico 2 W (RP2350, 4 MiB) | `BOOT2350.UF2` | `pico2-apps/` |

The Pico 2 W build requires an 8 KiB loader and a 4088 KiB App partition.
The separate `PICOCALC` build is [for RP2350B modules with 16 MB of flash and PSRAM](docs/PicoMite_App_User_Guide.md#the-picocalc).

### Install or update from the SD card

The upstream manual describes a standalone USB installation. On a PicoCalc
with UF2 Loader, use the SD procedure below. **Clear_Flash images erase
the bootloader and internal data.**

1. **Back up your programs and files first.** `A:` is internal flash and `B:`
   is the SD card. In [FM](docs/FM_User_Manual.md), check that the destination
   panel shows `B:` and use **F5** to copy. Save any program in memory too.
   An older or undeclared OS can lose its internal files. A change in the
   size of `A:` can cause PicoMite to reformat it on first boot.
2. Copy the **packaged** UF2 to the folder above on the same writable FAT32
   card. Keep the menu and the `UF2Loader/` folder intact. USB BOOTSEL
   bypasses the SD backup procedure.
3. Hold **F1** at startup. Select the UF2 and press **Enter** to review
   the change. **Run** starts the installed version. Check the names and
   the proposed action for your data. If a data-loss warning or an empty
   volume is unexpected, press **Esc**. Otherwise follow the prompts.
4. Keep power and the card connected until the restart. If interrupted,
   reopen the menu with the same card and UF2 to resume. The menu saves
   internal storage, including files saved on `A:` and settings, to the
   SD when you confirm an OS switch. Keep that card for the return trip.
   Files on `B:` stay on the card.

### First program

At the BASIC prompt, choose an unused filename on the SD card and type
`EDIT "B:/HELLO.BAS"`. Enter this line in the editor.

```basic
PRINT "Hello, PicoCalc!"
```

Press **F1** to save and exit, then type `RUN "B:/HELLO.BAS"`.
Without a card you can use `A:/HELLO.BAS` for both commands.
For English help, copy [docs/help.txt](docs/help.txt) to `PicoMite/help.txt`
on the SD and try `HELP EDIT`. [HELP](docs/HELP_File_Format.md) uses
`A:/help.txt` if the SD file is absent.

### Pause, power off or return to the menu

- **Standby** — tap ON/OFF or use `CPU STANDBY`. Tap ON/OFF to resume
  the session. `OPTION AUTOSLEEP 300` pauses after five idle minutes at
  the prompt, in EDIT or in FM. `OPTION AUTOSLEEP OFF` disables the timer.
- **Brightness** — use Alt+comma to dim the screen and Alt+period to
  brighten it. Zero is temporary on supported controllers. The stock
  BIOS stops at 16. Press Alt+Space to cycle the keyboard light.
  See `HELP OPTION BACKLIGHT LCD` and `HELP OPTION BACKLIGHT KBD`.
- **Power off** — save your work and close files before `CPU POWEROFF`.
  With a [compatible BIOS](https://github.com/RDeckard/PicoCalc/tree/master/Code/picocalc_keyboard),
  a long press can also request shutdown. Release ON/OFF as soon as shutdown
  starts. On reboot, a saved [editor draft](docs/FM_User_Manual.md#picocalc-drafts)
  reopens without running the program.
- **SD menu** — save and close files, leave the card inserted and use
  `CPU BOOTLOADER` at the prompt or in a program. PicoMite checks the menu,
  saves the display setting and restarts the Pico once into the menu.
  Running code and variables are lost. If a check fails, correct the
  reported problem and retry. Opening the menu alone does not back up `A:`.
  `UPDATE FIRMWARE` enters USB BOOTSEL.

## Upstream releases

[UKTailwind releases](https://github.com/UKTailwind/PicoMite/releases/latest)
provide standalone firmware. For a standalone installation, back up your
files, choose the matching board and configuration, and copy its UF2 to the
Pico in BOOTSEL mode. Writing an upstream image can replace the Pico
bootloader. Use the [SD procedure](#install-or-update-from-the-sd-card)
for the packaged builds above.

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

Builds use CMake, the arm-none-eabi GCC toolchain and the Raspberry Pi Pico SDK.
Use Make on Linux or the NMake helper on Windows.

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

## SD menu builds

After [getting the source](#getting-the-source) and installing the
[prerequisites](#prerequisites), run the block for your board from the
repository root. These shell examples use Python 3 and picotool 2.3.1.
Set `PICO_SDK_PATH` to the SDK root and `PICOTOOL_DIR` to the directory
containing `picotoolConfig.cmake`. Put the Arm tools and picotool on
`PATH`.

**Pico 1**

```sh
cmake -S . -B build-pico -DCOMPILE=PICO -DCMAKE_BUILD_TYPE=Release -Dpicotool_DIR="$PICOTOOL_DIR"
cmake --build build-pico --parallel
python3 tools/package_sd.py pico build-pico/PicoMite.uf2 build-pico/PicoMite-SD.uf2 8.00.00RC9-rd1b5
```

**Pico 2 W**

```sh
cmake -S . -B build-pico2_w -DCOMPILE=PICORP2350 -DPICOMITE_PICO2_W_UF2LOADER=ON -DCMAKE_BUILD_TYPE=Release -Dpicotool_DIR="$PICOTOOL_DIR"
cmake --build build-pico2_w --parallel
python3 tools/package_sd.py pico2_w build-pico2_w/PicoMite.uf2 build-pico2_w/PicoMite-SD.uf2 8.00.00RC9-rd2b5
```

Copy [the resulting `PicoMite-SD.uf2`](#install-or-update-from-the-sd-card)
from the matching build directory. The raw `PicoMite.uf2` lacks the
PCVOL1 declaration. The packaging tool requires the version shown in the
firmware banner and an unused output path.

## Windows build matrix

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
- **RP2350:** `PICORP2350` &nbsp; `PICOUSBRP2350` &nbsp; `VGARP2350` &nbsp; `VGAUSBRP2350` &nbsp; `WEBRP2350` &nbsp; `PICOBTRP2350` &nbsp; `PICOBTHRP2350` &nbsp; `HDMI` &nbsp; `HDMIUSB` &nbsp; `HDMIWEB` &nbsp; `HDMIUSBWIFI` &nbsp; `HDMIBTH` &nbsp; `PC3` &nbsp; `PICOCALC` &nbsp; `WEBUSBRP2350`

Use uppercase names with CMake. The batch helper accepts either case.

## Documentation

User manuals and per-feature guides live in [`docs/`](docs/), including the
main [PicoMite user manual](docs/PicoMite_User_Manual.docx) and the [Advanced Graphics manual](docs/Advanced%20Graphics%20Functions.docx) (GUI controls).
