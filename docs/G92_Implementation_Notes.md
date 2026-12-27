# G92 workspace coordinates in STEPPER

**Avoid G92 on a connected machine with this firmware.** The current
implementation stores the offset with the opposite sign to the one used for
position readback and planning. A subsequent move can target an unintended
position. This affects `STEPPER GC`, `STEPPER GS` and `STEPPER GCODE`.

## Why the positions disagree

In [stepper.c](../io/stepper.c), let `H` be the machine position in axis
units, calculated from the step count. Let `W` be the workspace position
requested for that same point. The units are millimetres for X, Y and Z
and degrees for A.

- `get_axis_position_mm()` and `planner_sync_to_physical()` use
  `workspace = H + offset`.
- Both G92 parsers store `offset = H - W`. The readback formula would require
  `offset = W - H` instead.
- `position_within_limits()` subtracts the stored offset to convert a workspace
  target to machine coordinates for configured X, Y and Z soft limits.
  A has no soft limits.

For example, at a machine position of 100 mm, requesting a workspace position
of 10 mm stores +90 mm. Readback then gives 190 mm. The expected offset is
−90 mm, which would give 10 mm. G92 itself does not move the axis.

## Checks for an offline test

1. For each syntax and axis, test unequal machine and workspace values.
   After G92, the step count must be unchanged and the reported and planned
   positions must both equal the requested value. The current code fails
   this check. Equal values mask the sign error.
2. Check the inverse conversion separately. With an offset of −50 mm
   and machine limits of 0 to 200 mm, workspace targets of 150 and 151 mm
   map to 200 and 201 mm respectively. Only the first is in range.
3. Check how offsets are cleared. Successful G28 homing clears all three
   X, Y and Z offsets, even when only some axes were homed. It leaves A
   unchanged. `STEPPER POSITION HOME` zeros all four position counters
   and offsets without moving the axes or finding a limit switch.

The offsets are fields of `stepper_system_t` in [stepper.h](../io/stepper.h).
`STEPPER STATUS` reports them. The firmware requires a known machine
position before accepting G92.
