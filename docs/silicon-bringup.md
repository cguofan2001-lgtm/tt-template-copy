# Silicon bring-up and acceptance

This procedure is prepared before manufacture. Silicon tests are NOT yet run.
Use the final approved shuttle datasheet and board documentation for board
power, voltage levels, chip orientation, SDK and project selection. The mux
address seen during development (32) is provisional; select the project by
its final name `tt_um_cguofan_alu8` or approved final address, never project 7621.

## Wiring and clock discipline

The ASIC consumes DATA on UI[7:0] and CONTROL on UIO[7:0]. All eight UIOs
are ASIC inputs (`uio_oe=0` in the design), so a host must DRIVE these pins.
Do not confuse ASIC output-enable bits with host GPIO direction controls.
The host READS UO[7:0]. Share ground and use the board's supported logic levels;
do not connect outputs from two devices to the same net.

1. Select this second design using the board's documented SDK.
2. Stop the project clock low before configuring host pins and controls.
3. Set DATA=0, CONTROL=0 and rst_n=0. Apply two slow, clean clock pulses.
4. Release rst_n=1. Read result=0, A=0, B=0, FLAGS=2 by selecting the views.
5. Start at 1 kHz or slower. Leave data and control stable for at least
   10 microseconds before and after each rising edge at this initial speed.
6. Only after slow tests succeed, use a synchronous host and verify at the
   approved 1 MHz target with setup/hold from the final timing report.

A command is NOT edge detected. One EXEC per rising edge means repeated EXEC
with ACC=1 repeatedly accumulates. Switches and bouncing buttons are not
safe real-silicon clocks. Use a microcontroller, pattern generator or
properly debounced single-step source; a logic analyzer is recommended.

## Transactions and register views

`load_A(x)`: DATA=x, CONTROL=0x01, pulse once, CONTROL=0.
`load_B(x)`: DATA=x, CONTROL=0x02, pulse once, CONTROL=0.
`exec(op,acc)`: CONTROL=3 | (op<<2) | (acc<<5), pulse once, CONTROL=0.
`read(view)`: CONTROL=view<<6, settle, sample UO. No clock pulse.
Views: 0 RESULT, 1 A, 2 B, 3 FLAGS. Bit order is LSB first in pin numbering.
Flags byte: bit0 C, bit1 Z, bit2 N, bit3 V; upper four bits must be zero.

## Minimum directed acceptance vectors

Each row starts with load_A and load_B, then executes with ACC=0.

| A | B | OP | Result | Flags | Meaning |
|---|---|---|---|---|---|
| 0x00 | 0x00 | ADD=0 | 0x00 | 0x02 | zero |
| 0xFF | 0x01 | ADD=0 | 0x00 | 0x03 | unsigned carry and zero |
| 0x7F | 0x01 | ADD=0 | 0x80 | 0x0C | signed positive overflow |
| 0x80 | 0x80 | ADD=0 | 0x00 | 0x0B | signed negative overflow |
| 0x00 | 0x01 | SUB=1 | 0xFF | 0x04 | borrow, C=0 |
| 0x80 | 0x01 | SUB=1 | 0x7F | 0x09 | subtraction overflow, no borrow |
| 0x55 | 0x55 | SUB=1 | 0x00 | 0x03 | equality, no borrow |
| 0xAA | 0x55 | AND=2 | 0x00 | 0x02 | bitwise AND |
| 0xAA | 0x55 | OR=3 | 0xFF | 0x04 | bitwise OR |
| 0xAA | 0x55 | XOR=4 | 0xFF | 0x04 | bitwise XOR |
| 0xAA | ignored | NOT=5 | 0x55 | 0x00 | complement |
| 0x81 | ignored | SHL=6 | 0x02 | 0x01 | logical shift, old bit7 becomes C |
| 0x81 | ignored | SHR=7 | 0x40 | 0x01 | zero-fill, old bit0 becomes C |

Then execute ADD with A=127 and B=1, obtaining 128/flags=12. Execute ADD
again with ACC=1, obtaining 129/flags=4. Confirm A=127 and B=1 are unchanged.
Verify HOLD preserves all views, loading A/B preserves result/flags, and
clocking reset returns all state to [RESULT,A,B,FLAGS]=[0,0,0,2].

For automated hardware testing, reuse the independent arithmetic model and
seeded vector generation in `test/test.py`, replacing only Bus transactions
with the board's documented host calls. Compare all four views after every
mixed command. Keep the exact seed and first failing transaction in the log.

## Record evidence and limits

Record chip/board identity, approved revision SHA, selected mux address,
clock frequency, supply conditions, host software revision, test seed,
vector count, failures and logic-analyzer traces. Repeat reset/power-on
and test at the supported board supply and clock settings. Do not overclock
or vary supply outside documented limits. A room-temperature board test is
functional silicon evidence, not full process/voltage/temperature qualification.

Before submission, separately inspect the official run's DRC, LVS, antenna,
setup/hold, synthesis warnings and area reports. A green workflow alone is
not a substitute for those individual reports. Before silicon exists, mark
hardware acceptance as pending rather than claiming this procedure passed.
