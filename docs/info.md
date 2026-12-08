## How it works

An 8-bit synchronous ALU with A, B and result registers, accumulator feedback,
and carry, zero, negative and signed-overflow flags. ADD/SUB share one adder.
Manufacturing source: `src/project.v`. The Wokwi demonstration is generated from
the same RTL and is maintained separately from the manufacturing source list.

Commands are sampled on rising clk edges when ena=1. Active-low rst_n is
synchronous, overrides ena, clears A/B/result/C/N/V and sets Z=1.
ena=0 freezes all registers, but readback remains active.
Inputs must meet setup/hold. There are no switch synchronizers or button
debouncers: use a synchronous host, or set switches with clock stopped and
then apply one clean pulse.

| Pins | Function |
|---|---|
| ui[7:0] | 8-bit data input, bit 0 least significant |
| uo[7:0] | Selected readback |
| uio[1:0] | CMD: 0 HOLD, 1 load A, 2 load B, 3 execute |
| uio[4:2] | OP: operation code below |
| uio[5] | ACC: 0 uses A as left operand, 1 uses previous result |
| uio[7:6] | VIEW: 0 result, 1 A, 2 B, 3 flags |

All UIO pins are inputs; uio_oe and uio_out are zero. VIEW is combinational
and changes without a clock edge. Flags read as `0000VNZC` (C bit 0, Z bit 1,
N bit 2, V bit 3), always referring to the last executed result.
Load A/B preserves result and flags. Execute preserves A/B.
Commands are levels, sampled on EVERY edge; holding EXEC and ACC repeats
accumulation. Return CMD to HOLD when using a free-running clock.

| OP | Operation, LHS = ACC ? result : A | C | V |
|---|---|---|---|
| 0 | LHS + B modulo 256 | unsigned carry | signed overflow |
| 1 | LHS - B modulo 256 | 1 = no borrow | signed overflow |
| 2 | LHS AND B | 0 | 0 |
| 3 | LHS OR B | 0 | 0 |
| 4 | LHS XOR B | 0 | 0 |
| 5 | NOT LHS, B ignored | 0 | 0 |
| 6 | logical left shift by 1, B ignored | old bit 7 | 0 |
| 7 | logical right shift by 1, B ignored | old bit 0 | 0 |

Z indicates a zero result; N copies result bit 7. There is no carry-in,
arithmetic right shift, variable shift, multiplier, or instruction memory.
Target clock: 1 MHz; physical timing and area require GDS verification.

## How to test

Set DATA/CONTROL while clk is low, then pulse once. To reset, set rst_n=0,
pulse clk, then restore rst_n=1. The Wokwi single-step button supplies the clock.

| Step | DATA | CONTROL | Result | Flags |
|---|---|---|---|---|
| Load A | 0x7F | 0x01 | 0x00 | 0x02 |
| Load B | 0x01 | 0x02 | 0x00 | 0x02 |
| ADD | ignored | 0x03 | 0x80 | 0x0C |
| Accumulate ADD | ignored | 0x23 | 0x81 | 0x04 |
| SUB using A | ignored | 0x07 | 0x7E | 0x01 |

Read flags with CONTROL=0xC0, A with 0x40, B with 0x80, result with 0x00.
No clock pulse is needed for reads. For carry/zero, A=0xFF, B=1, ADD gives
result=0 and flags=3. For borrow, A=0, B=1, SUB gives result=0xFF and flags=4.

Pin-only Cocotb tests cover reset/readback, boundary cases for all operations,
seeded accumulator sequences, enable/hold/reset priority, no-edge behavior,
and repeated level commands. RTL additionally exhausts all 524,288 combinations
of 8 operations and 256 x 256 operands. Gate simulation runs the same interface
suite, with the exhaustive sweep reserved for RTL.

## External hardware

Tiny Tapeout demo board plus a synchronous microcontroller host. A logic
analyzer is useful. Wokwi uses two 8-way switch banks, eight LEDs, RESET and
a manual clock; no separate behavioral ALU implementation is used.
