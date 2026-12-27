"""Probe the linked PicoCalc commands without hardware.

Run with Python, pyelftools and Unicorn 2:
    python tools/test_picocalc_power.py build-pico/PicoMite.elf build-pico2_w/PicoMite.elf

Use unstripped Release ELFs for the two PicoCalc profiles. The CPU runs
pcRegister, PicoCalcBacklight and pcSoftCut. Only SDK I/O, keyboard
synchronization and the boundary with persistent options are stubbed.
"""
from pathlib import Path
import sys

from elftools.elf.elffile import ELFFile
import unicorn as uc
from unicorn.arm_const import (UC_ARM_REG_R0 as R0, UC_ARM_REG_R1 as R1,
                               UC_ARM_REG_R2 as R2, UC_ARM_REG_R3 as R3,
                               UC_ARM_REG_SP as SP, UC_ARM_REG_PC as PC,
                               UC_ARM_REG_LR as LR, UC_CPU_ARM_CORTEX_M0,
                               UC_CPU_ARM_CORTEX_M33)


def test(path):
    cpu = uc.Uc(uc.UC_ARCH_ARM, uc.UC_MODE_THUMB | uc.UC_MODE_MCLASS)
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        symbols = {s.name: s["st_value"] & ~1 for s in
                   elf.get_section_by_name(".symtab").iter_symbols() if s.name}
        m0 = symbols["_fw_flash_target_offset"] == 0xf0000
        cpu.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_M0 if m0 else UC_CPU_ARM_CORTEX_M33)
        cpu.mem_map(0x10000000, 0x400000)
        cpu.mem_map(0x20000000, 0x82000)
        for seg in elf.iter_segments():
            if seg["p_type"] == "PT_LOAD" and seg["p_filesz"]:
                cpu.mem_write(seg["p_vaddr"], seg.data())

    stop = 0x103ffff0
    trace, sleeps, saved = [], [], []

    def hook(name, func):
        def trap(machine, pc, size, data):
            result = func(*(machine.reg_read(r) for r in (R0, R1, R2, R3)))
            machine.reg_write(R0, (result or 0) & 0xffffffff)
            machine.reg_write(PC, machine.reg_read(LR))
        addr = symbols[name]
        cpu.hook_add(uc.UC_HOOK_CODE, trap, None, addr, addr)

    def call(name, *args):
        trace.clear()
        sleeps.clear()
        for reg, value in zip((R0, R1), args):
            cpu.reg_write(reg, value)
        cpu.reg_write(SP, 0x20041f00 if m0 else 0x20081f00)
        cpu.reg_write(LR, stop | 1)
        cpu.emu_start(symbols[name] | 1, stop, count=10000)
        assert cpu.reg_read(PC) == stop
        return cpu.reg_read(R0)

    def write(bus, device, pointer, size):
        assert device == 0x1f and size in (1, 2)
        frame = bytes(cpu.mem_read(pointer, size))
        trace.append(frame)
        return -2 if frame == timeout else size

    def read(bus, device, pointer, size):
        assert device == 0x1f and size == 2
        reply = replies[trace[-1]]
        if reply:
            cpu.mem_write(pointer, reply)
        return len(reply) if reply else -2

    hook("PicoCalcSTMTake", lambda *_: 0)
    hook("time_us_64", lambda *_: cpu.reg_write(R1, 0))
    hook("sleep_ms", lambda ms, *_: sleeps.append(ms))
    hook("i2c_write_blocking_until", write)
    hook("i2c_read_blocking_until", read)
    hook("pcRememberLcd", lambda level, *_: saved.append(level) or 1)
    lcd = b"\x29\xb0"
    timer = b"\x28\xa2"
    for screen in (lcd, timer, b"\x28\xb0", b"\x29\xb1", b"\x29", b"\0\0", b""):
        for clock in (timer, lcd, b"\x29\xa2", b"\x28\xa3", b"\x28", b"\0\0", b""):
            replies = {b"\x29": screen, b"\x28": clock, b"\xa9\0": b"\x29\0"}
            for floor in (0, 16):
                replies[b"\x85\0"] = bytes([5, floor])
                timeout = None
                assert call("PicoCalcBacklight", 0, 0) == 1
                assert trace == [b"\x29", b"\xa9\0" if screen == lcd else b"\x85\0"]
                assert not saved
                off = b"\xa8\2" if clock == timer else b"\x8e\2"
                for timeout in (None, off):
                    call("pcSoftCut")
                    assert trace == [b"\x28", off] and sleeps[-1] == 7000
    timeout = None
    for ack in (b"\x29\x10", b"\x05\0", b"\x29", b""):
        replies = {b"\x29": lcd, b"\xa9\0": ack}
        assert call("PicoCalcBacklight", 0, 0) == 0
        assert trace == [b"\x29", b"\xa9\0"] and not saved
    for value, level in ((1, 16), (15, 16), (16, 16), (48, 48), (255, 240)):
        frame = bytes([0x85, level])
        replies = {frame: bytes([5, level])}
        assert call("PicoCalcBacklight", 0, value) == 1
        assert trace == [frame] and saved.pop() == level
    print("PASS", path, "49 independent capability pairs, both legacy floors,"
          " lost writes, bad LCD acknowledgements, explicit zero only")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) < 2:
        sys.exit("Run without -O and supply at least one PicoMite.elf")
    for image in sys.argv[1:]:
        test(Path(image))
