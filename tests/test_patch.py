#!/usr/bin/env python3
"""Run the real coin calculation, stock and patched, in a CPU emulator.

Usage: python3 tests/test_patch.py <EUR 11.17 HOME Menu .code>
Needs: pip install unicorn. The .code is Nintendo's, so it is not in this repository.
"""
import importlib.util
import pathlib
import random
import struct
import sys

from unicorn import UC_ARCH_ARM, UC_HOOK_CODE, UC_MODE_ARM, Uc
from unicorn.arm_const import (UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R2,
                               UC_ARM_REG_R3, UC_ARM_REG_R4, UC_ARM_REG_R7, UC_ARM_REG_R8,
                               UC_ARM_REG_R9, UC_ARM_REG_SP)

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("make_patch", ROOT / "make_patch.py")
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)

DAY = 86400000
RAM = 0x8000000
# Addresses in the EUR 11.17 HOME Menu.
START, END = 0x164280, 0x1645C8
DATE_TO_MS, TOTAL_STEPS, STEP_HISTORY = 0x21860C, 0x163FEC, 0x215AC8


def apply_ips(code, ips):
    code, i = bytearray(code), 5
    while ips[i:i + 3] != b"EOF":
        offset, size = int.from_bytes(ips[i:i + 3], "big"), int.from_bytes(ips[i + 3:i + 5], "big")
        code[offset:offset + size] = ips[i + 5:i + 5 + size]
        i += 5 + size
    return bytes(code)


class Home:
    def __init__(self, code):
        self.uc = Uc(UC_ARCH_ARM, UC_MODE_ARM)
        self.uc.mem_map(0x100000, 0x300000)
        self.uc.mem_write(0x100000, code)
        self.uc.mem_map(RAM, 0x20000)
        self.uc.hook_add(UC_HOOK_CODE, self.hook)

    def hook(self, uc, address, _size, _data):
        """Stand in for the three system functions the calculation calls."""
        reg = uc.reg_read
        if address == DATE_TO_MS:
            uc.mem_write(reg(UC_ARM_REG_R0), struct.pack("<q", reg(UC_ARM_REG_R3) * DAY))
        elif address == TOTAL_STEPS:
            uc.reg_write(UC_ARM_REG_R0, sum(self.steps.values()))
        elif address == STEP_HISTORY:
            day = (reg(UC_ARM_REG_R2) | reg(UC_ARM_REG_R3) << 32) // DAY
            hours = [self.steps.get(day, 0) // 24] * 24
            hours[23] += self.steps.get(day, 0) % 24
            uc.mem_write(reg(UC_ARM_REG_R0), struct.pack("<24H", *hours))
        else:
            return
        uc.reg_write(UC_ARM_REG_PC, reg(UC_ARM_REG_LR))

    def update(self, save, day, steps):
        self.steps = steps
        uc, sp = self.uc, RAM + 0x8000
        uc.mem_write(RAM, struct.pack("<IHHIIHBB", 0x4F00, *save))
        uc.mem_write(sp, bytes(0xA0))
        uc.mem_write(sp + 0x34, struct.pack("<HHBB", 2026, 0, 1, day))
        for reg, value in ((UC_ARM_REG_SP, sp), (UC_ARM_REG_R4, RAM), (UC_ARM_REG_R9, 0),
                           (UC_ARM_REG_R7, day * DAY & 0xFFFFFFFF), (UC_ARM_REG_R8, day * DAY >> 32)):
            uc.reg_write(reg, value)
        uc.emu_start(START, END)
        return struct.unpack("<IHHIIHBB", uc.mem_read(RAM, 20))[1:]

    def walk(self, walks, coins=0):
        """Total coins and coins today after a list of (day, steps)."""
        steps, save = {1: 0}, (coins, 0, 0, 0, 2026, 1, 1)
        for day, count in walks:
            steps[day] = steps.get(day, 0) + count
            save = self.update(save, day, steps)
        return save[:2]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    code = tool.read_code(pathlib.Path(sys.argv[1]).read_bytes())
    ips, _ = tool.make_patch(code)
    shipped = ROOT / "luma/titles/0004003000009802/code.ips"
    assert shipped.read_bytes() == ips, "the shipped code.ips is not what the tool builds"
    stock, patched = Home(code), Home(apply_ips(code, ips))

    assert stock.walk([(1, 1600)]) == (10, 10)
    assert patched.walk([(1, 1600)]) == (16, 16)
    assert patched.walk([(1, 1000), (1, 600)]) == (16, 16)
    assert patched.walk([(1, 1600), (2, 1600)]) == (32, 16)
    assert patched.walk([(1, 1600)], 295) == (300, 5)
    # Past 65,535 steps in one day, starting from a balance that never reaches 300.
    save = patched.update((0, 655, 65500, 65500, 2026, 1, 1), 1, {1: 65600})
    save = patched.update(save, 1, {1: 65700})
    assert save[0] == 2, save

    rng = random.Random(3)
    for _ in range(300):
        low = [(day, rng.randrange(0, 333)) for day in range(1, 5) for _ in range(3)]
        assert stock.walk(low) == patched.walk(low), low
        walks = [(day, rng.randrange(0, 1500)) for day in range(1, 4) for _ in range(5)]
        total = {}
        for day, count in walks:
            total[day] = total.get(day, 0) + count
        assert patched.walk(walks)[0] == min(300, sum(n // 100 for n in total.values())), walks
    print("All checks passed.")


if __name__ == "__main__":
    main()
