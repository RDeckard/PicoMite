# `gui_demo_320x240.bas` — Multi-firmware GUI demonstration

## Overview

[`gui_demo_320x240.bas`](../Bas/gui_demo_320x240.bas) simulates a pump
control panel. It includes keyboard and touch handlers. The optional
mouse setup is shown below.

| Input device           | Mechanism                                                |
| ---------------------- | -------------------------------------------------------- |
| Touch screen           | `GUI INTERRUPT TouchDown, TouchUp`                       |
| Mouse (USB HID or PS/2)| `GUI CURSOR LINK MOUSE`                                  |
| Keyboard               | `INKEY$` loop driving `GUI CURSOR` and `GUI CLICK`       |

The same `TouchDown` / `TouchUp` subs handle every source, so the
application logic is written only once.

The program is laid out for a 320×240 canvas — small enough to run on
the cheapest ILI9341/ILI9488 LCDs and on `MODE 2` of the VGA and HDMI
builds.

## Prerequisite

Save your work. At the prompt, use `OPTION LIST` to check the current
GUI setting. If it is absent or below 50, enter the following command.
It saves the option and restarts the board.

```basic
OPTION GUI CONTROLS 50
```

The brightness control has reference number 50, so counting widgets
alone underestimates the required setting.

**Before running**, make these changes in a copy of the demo.

- On an LCD such as the PicoCalc, remove `MODE 2`. Use an active display
  of at least 320×240 pixels. Keep `MODE 2` on VGA and HDMI builds.
- Add `DIM INTEGER held = 0` after `Dim k$`. The D and U handlers use
  this variable and the program sets `OPTION EXPLICIT`.

## Supported firmware

The table shows which builds provide `GUICONTROLS`. Touch and mouse
input require the corresponding hardware and configuration.

| Build                                | GUI controls | Touch | Mouse                       | Keyboard      |
| ------------------------------------ | :----------: | :---: | --------------------------- | ------------- |
| PicoMite **PICO** (RP2040 LCD)       |     yes      |  yes  | PS/2                        | PS/2          |
| PicoMite **PICOUSB** (RP2040 LCD)    |     yes      |  yes  | USB HID                     | USB HID       |
| PicoMite **PICORP2350**              |     yes      |  yes  | PS/2                        | PS/2          |
| PicoMite **PICOUSBRP2350**           |     yes      |  yes  | USB HID                     | USB HID       |
| PicoMiteVGA **VGARP2350**            |     yes      |   —   | PS/2                        | PS/2          |
| PicoMiteVGA **VGAUSBRP2350**         |     yes      |   —   | USB HID                     | USB HID       |
| PicoMiteHDMI **HDMI**                |     yes      |   —   | PS/2                        | PS/2          |
| PicoMiteHDMI **HDMIUSB**             |     yes      |   —   | USB HID                     | USB HID       |
| WebMite **WEBRP2350** (with LCD)     |     yes      |  yes  | PS/2                        | PS/2          |
| PicoMiteBT **PICOBTRP2350**          |     yes      |  yes  | PS/2                        | PS/2 + BT HID |
| PicoMiteBT **PICOBTHRP2350**         |     yes      |  yes  | USB HID                     | USB HID + BT  |
| WebMite **WEB** (RP2040)             |    **no**    |   —   | —                           | —             |
| PicoMiteVGA **VGA** / **VGAUSB** (RP2040) | **no**  |   —   | —                           | —             |
| PicoMite **PICOMIN**                 |    **no**    |   —   | —                           | —             |

A few notes that aren't obvious from the table:

* "PS/2" rows are non-USB-host builds and pick up a mouse via
  [mouse.c](../input/mouse.c) on the configured `MOUSE_CLOCK` /
  `MOUSE_DATA` pins. "USB HID" rows are USB-host builds and pick up a
  mouse through [USBKeyboard.c](../input/USBKeyboard.c) (`HID[1].Device_type == 2`).
* RP2040 VGA / WebMite firmware compiles the mouse driver but does
  **not** define `GUICONTROLS` — the `Ctrl[]` heap reservation is too
  expensive for the available RAM. See [the build settings](../CMakeLists.txt).
* The WEBRP2350 build *does* enable `GUICONTROLS` and *does* drive an
  attached LCD. The plain RP2040 WEB build lacks GUI controls.

## Input handling

### 1. Keep the display and cursor in sync

`GUI CURSOR ON` enables a *soft* cursor — a sprite that the firmware
overlays on the screen by saving and restoring the pixels beneath it.
Mouse and keyboard input naturally move that cursor; the touch path
does not, so the demo updates it explicitly inside `TouchDown`:

```basic
Sub TouchDown
  Local Integer tx, ty
  tx = Touch(x) : ty = Touch(y)
  If Not (tx = -1 Or ty = -1) Then
    GUI Cursor tx, ty        ' make the cursor follow the finger
    mx = tx : my = ty        ' keep the keyboard's idea in step
  EndIf
  ...
```

The result is that, no matter which input device the user picks up
next — finger, mouse, or arrow keys — the cursor is already at the
last interaction point.

### 2. Optional mouse support

To use a mouse, add these lines after `GUI Cursor On` and before
`GUI Interrupt`.

```basic
On Error Skip
GUI Cursor Link Mouse
```

`GUI CURSOR LINK MOUSE` exists on every build that defines
`GUICONTROLS`, regardless of mouse type — it is the same command for
USB HID and PS/2. What it raises at run time is **"No mouse
connected"** if `cursor_have_mouse()` cannot find a live mouse
([Pointer.c](../graphics/Pointer.c)). That is the case the
`On Error Skip` is there for: the demo wants to keep running and use
touch / keyboard, not abort because the user didn't plug in a mouse.

The probe also gracefully handles any historical firmware that
predates the `LINK MOUSE` subcommand and reports it as a syntax
error.

Once linked, the soft cursor follows the physical mouse and the
mouse's left button is dispatched through the same touch machinery
described next.

### 3. Unify all three input paths through the touch interrupt

```basic
GUI Interrupt TouchDown, TouchUp
```

`TouchDown` and `TouchUp` are fired for:

* A real touch from the LCD panel.
* A real click from a linked mouse (USB HID or PS/2 — `GUI CURSOR
  LINK MOUSE` re-routes mouse-button events into the touch
  dispatcher).
* A synthetic `GUI CLICK` issued from the keyboard fallback loop —
  the engine dispatches `GUI CLICK` through the *same* code path as a
  touch, so the interrupts fire there too.

That last point is what removes all per-input-source branching from
the program. There is no "if touch then... else if mouse then..." —
every input shows up at `Touch(REF)` in `TouchDown` as the control
the cursor was over when the click happened.

### 4. Keyboard fallback loop

For builds where neither touch nor mouse is available at the moment
(a bare HDMI build with no mouse plugged in, for example), the main
`Do … Loop` provides a pointer the user can drive from any PS/2 or
USB keyboard:

| Key          | Action                                                   |
| ------------ | -------------------------------------------------------- |
| ← → ↑ ↓      | Move the soft cursor by `stepx` pixels (4 px)            |
| Space        | `GUI Click mx, my` — momentary press-release             |
| `D` / `d`    | `GUI Click Down` — start a held press                    |
| `U` / `u`    | `GUI Click Up` — release the held press                  |
| `Esc`/`Q`/`q`| Exit the program cleanly                                 |

After each move the cursor coordinates are clamped to the visible
canvas so the cursor cannot run off-screen and lose its background.

The held-press support exists so this same demo can be reused as a
drag-test harness: press `D`, walk the cursor across the screen with
the arrow keys, then `U`. MMBasic binds the click to whichever
control was hit on `Down`, so dragging across other controls does
not retrigger them — matching real touch and real mouse behaviour.

Release any held press with U before exiting. For automatic cleanup,
add these lines just after `Loop`.

```basic
If held Then GUI Click Up
GUI Cursor Off
```

## The control set

The panel uses these widgets.

| Widget       | Purpose in this demo                                  |
| ------------ | ----------------------------------------------------- |
| `Caption`    | Static labels (heading, "Pump", "Flow Rate", "Hi:" …) |
| `Switch`     | Pump ON / OFF                                         |
| `Displaybox` | Read-only flow-rate value                             |
| `Frame`      | Visual grouping (Power, Alarm, Log File)              |
| `Radio`      | Power mode: Economy / Normal / High                   |
| `Numberbox`  | Editable Hi and Lo alarm thresholds                   |
| `Button`     | Momentary "TEST" alarm                                |
| `LED`        | Status indicators ("Running", "Alarm")                |
| `Checkbox`   | Logging enable + per-event filters                    |
| `Textbox`    | Log file name                                         |
| `Spinbox`    | Back-light percentage                                 |

Every control declares a reference number (a small integer) via
`Const`. Those constants are passed to `GUI` commands when the
control is built, and matched against `Touch(REF)` in the interrupt
handler.

## What each control actually does

The application logic lives entirely inside `TouchDown` / `TouchUp`:

* `sw_pmp` (the pump switch) — copies its state to the green
  "Running" LED, recomputes the flow-rate display, and forces the
  power-mode radio group back to Normal.
* `r_econ` / `r_norm` / `r_hi` — recompute the displayed flow rate
  using a different multiplier (18.3, 20.1, 23.7). When the pump is
  off, multiplying by `CtrlVal(sw_pmp) = 0` yields zero.
* `pb_test` (the "TEST" button) — lights the red "Alarm" LED on
  `TouchDown`, extinguishes it on `TouchUp`. This is the only control
  that uses both interrupts; everything else is a momentary action.
* `cb_enabled` — enables or disables the six logging-related widgets
  with `GUI Restore` / `GUI Disable`. Disabled widgets are drawn dim
  and ignore further input.
* `sb_bright` — feeds its value (10–100 in steps of 10) straight to
  the firmware `Backlight` command. On firmware without a controllable
  backlight, `Backlight` is a no-op.

Numberboxes (`nbr_hi`, `nbr_lo`) and the file-name textbox
(`tb_fname`) do not appear in the `Select Case` at all — they are
edited in place by the firmware's built-in input handler, and the
program would simply read their current `CtrlVal(...)` if it were
doing real work.

## Layout

The screen is divided into three vertical columns:

```
+-----------+--------+--------------+
| Pump      | LEDs   | Log File     |
| Switch    | Run    | [x] Log On   |
|           | Alarm  | File Name    |
| Flow Rate |        | LOGFILE.TXT  |
|  20.1     | Alarm  |              |
|           | Hi: 35 | Record:      |
| Power     | Lo: 16 | [x] Flow     |
|  o Econ   | [TEST] | [x] Alarms   |
|  * Normal |        | [x] Warnings |
|  o High   |        |              |
|           |        | Back Light   |
|           |        | [- 100  +]   |
+-----------+--------+--------------+
```

All x/y coordinates are absolute pixel positions inside the 320×240
canvas. The numbers chosen by the original author have been preserved
unchanged so the demo continues to render identically on every
firmware build it has historically been tested on.

## Extending the demo

* **Add a new control**: pick an unused reference-number constant,
  declare it at the top of the file, create the widget in the build
  section, and add a `Case` in `TouchDown` (and optionally
  `TouchUp`).
* **Add a new input source**: do nothing. As long as the new device
  ultimately drives `GUI CURSOR` + `GUI CLICK` or fires the touch
  interrupt, the existing handlers will pick it up.
* **Run on a different resolution**: change the four section anchors
  (the column-x positions 5, 115, 210 and the LED column at 125), or
  select a larger video mode and re-flow the
  layout. The compatibility scaffolding is independent of the
  layout numbers.
