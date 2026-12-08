"""Pin-only suite, shared unchanged between RTL and GF180 gate simulation."""
import os
import random
import cocotb
from cocotb.triggers import Timer


def reference(a, b, op):
    # Signed integer ranges are independent of RTL's sign-bit overflow formula.
    sa, sb = (a if a < 128 else a - 256), (b if b < 128 else b - 256)
    c = v = 0
    if op == 0:
        raw = a + b
        r, c, v = raw & 255, int(raw > 255), int(not -128 <= sa + sb <= 127)
    elif op == 1:
        r, c, v = (a-b) & 255, int(a >= b), int(not -128 <= sa-sb <= 127)
    elif op == 2:
        r = a & b
    elif op == 3:
        r = a | b
    elif op == 4:
        r = a ^ b
    elif op == 5:
        r = a ^ 255
    elif op == 6:
        r, c = (a*2) & 255, a // 128
    else:
        r, c = a // 2, a % 2
    return r, c | (int(r == 0) << 1) | (int(r >= 128) << 2) | (v << 3)


class Bus:
    def __init__(self, dut):
        self.d = dut

    async def tick(self, control=0, data=0):
        self.d.clk.value = 0
        self.d.uio_in.value = control
        self.d.ui_in.value = data
        await Timer(500, unit="ns")
        self.d.clk.value = 1
        await Timer(500, unit="ns")
        self.d.clk.value = 0

    async def read(self, view=0):
        self.d.uio_in.value = view << 6
        await Timer(100, unit="ns")
        assert int(self.d.uio_oe.value) == 0
        assert int(self.d.uio_out.value) == 0
        return int(self.d.uo_out.value)

    async def reset(self):
        self.d.ena.value = 1
        self.d.rst_n.value = 0
        await self.tick()
        await self.tick()
        self.d.rst_n.value = 1
        assert [await self.read(i) for i in range(4)] == [0, 0, 0, 2]

    async def execute(self, a, b, op, acc=False):
        await self.tick(1, a)
        await self.tick(2, b)
        await self.tick(3 | (op << 2) | (int(acc) << 5))


@cocotb.test()
async def reset_and_register_readback(dut):
    bus = Bus(dut)
    await bus.reset()
    await bus.tick(1, 0xA5)
    await bus.tick(2, 0x3C)
    assert [await bus.read(i) for i in range(4)] == [0, 0xA5, 0x3C, 2]
    await bus.tick(3)
    assert await bus.read() == 0xE1
    await bus.reset()


@cocotb.test()
async def directed_operations_and_flags(dut):
    bus = Bus(dut)
    await bus.reset()
    edges = [0, 1, 2, 0x3F, 0x7E, 0x7F, 0x80, 0x81, 0xFE, 0xFF]
    for op in range(8):
        for a in edges:
            for b in edges:
                await bus.execute(a, b, op)
                r, f = reference(a, b, op)
                assert await bus.read() == r, (a, b, op, r)
                assert await bus.read(3) == f, (a, b, op, f)


@cocotb.test()
async def accumulator_sequence(dut):
    bus = Bus(dut)
    await bus.reset()
    rng = random.Random(7634)
    result = 0
    for _ in range(1000):
        a, b, op = rng.randrange(256), rng.randrange(256), rng.randrange(8)
        await bus.execute(a, b, op, acc=True)
        result, flags = reference(result, b, op)
        assert await bus.read() == result
        assert await bus.read(3) == flags
        assert await bus.read(1) == a
        assert await bus.read(2) == b


@cocotb.test()
async def enable_hold_and_reset_priority(dut):
    bus = Bus(dut)
    await bus.reset()
    await bus.execute(0x7F, 1, 0)
    expected = [0x80, 0x7F, 1, 12]
    dut.ena.value = 0
    for cmd in range(4):
        await bus.tick(cmd | (7 << 2) | 32, 0xFF)
        assert [await bus.read(i) for i in range(4)] == expected
    dut.rst_n.value = 0
    await bus.tick(3, 0xFF)
    assert [await bus.read(i) for i in range(4)] == [0, 0, 0, 2]
    dut.rst_n.value = 1
    dut.ena.value = 1
    await bus.execute(42, 9, 1)
    expected = [33, 42, 9, 1]
    for ctl in range(0, 256, 4):
        await bus.tick(ctl, 0xEE)
        assert [await bus.read(i) for i in range(4)] == expected


@cocotb.test()
async def no_edge_no_write_and_repeated_command(dut):
    bus = Bus(dut)
    await bus.reset()
    await bus.execute(1, 2, 0)
    dut.uio_in.value = 3 | 32
    dut.ui_in.value = 255
    await Timer(1000, unit="ns")
    assert await bus.read() == 3
    for expected in [5, 7, 9, 11]:
        await bus.tick(3 | 32)
        assert await bus.read() == expected
    dut.rst_n.value = 0
    await Timer(1000, unit="ns")
    assert await bus.read() == 11
    await bus.tick()
    assert await bus.read() == 0


@cocotb.test()
async def randomized_protocol_scoreboard(dut):
    """Random mixed commands, controls, enable and reset; observe only pins."""
    bus = Bus(dut)
    await bus.reset()
    rng = random.Random(0x7634A1)
    a = b = result = 0
    flags = 2
    for cycle in range(4096):
        control, data = rng.randrange(256), rng.randrange(256)
        enabled = int(rng.randrange(5) != 0)
        reset_n = int(rng.randrange(64) != 0)
        dut.ena.value = enabled
        dut.rst_n.value = reset_n
        old_result = result
        if not reset_n:
            a = b = result = 0
            flags = 2
        elif enabled:
            command = control & 3
            if command == 1:
                a = data
            elif command == 2:
                b = data
            elif command == 3:
                lhs = old_result if control & 32 else a
                result, flags = reference(lhs, b, (control >> 2) & 7)
        await bus.tick(control, data)
        selected = [result, a, b, flags][control >> 6]
        # Also check the view chosen AT the edge, before read() changes VIEW.
        await Timer(100, unit="ns")
        assert int(dut.uo_out.value) == selected, (cycle, control, data)
        assert [await bus.read(i) for i in range(4)] == [result, a, b, flags]


@cocotb.test(skip=os.environ.get("EXHAUSTIVE") != "1")
async def exhaustive_all_operand_pairs(dut):
    bus = Bus(dut)
    await bus.reset()
    count = 0
    for op in range(8):
        for a in range(256):
            await bus.tick(1, a)
            for b in range(256):
                await bus.tick(2, b)
                await bus.tick(3 | (op << 2))
                result, flags = reference(a, b, op)
                assert await bus.read() == result, (a, b, op)
                assert await bus.read(3) == flags, (a, b, op)
                count += 1
    dut._log.info("Exhaustive ALU comparisons passed: %d", count)
