# 8-bit ALU and Accumulator — Tiny Tapeout GF 26g

Independent second project by Chen Guofan, targeting one GF180 1x1 tile.
Registered ALU with shared ADD/SUB, logic, single-bit shifts, accumulator
feedback, and carry/zero/negative/signed-overflow flags.

- [Manufacturing RTL](src/project.v)
- [Pinout, protocol and demonstration](docs/info.md)
- [Silicon bring-up and acceptance procedure](docs/silicon-bringup.md)
- [Pin-level RTL and gate tests](test/test.py)
- [Generated Wokwi adapter](wokwi/alu8.chip.v)
- [Wokwi project](https://wokwi.com/projects/482824735632529409)
- [Tiny Tapeout project 7634](https://app.tinytapeout.com/projects/7634)

The existing template revision is not an ALU. Prepare a new revision only
after RTL, GDS, gate simulation, docs and precheck succeed and the owner reviews it.
CI success or a merged shuttle PR does not establish manufacture or silicon validation.

## Verify

```
python scripts/sync_wokwi.py --check
pip install -r test/requirements.txt
EXHAUSTIVE=1 make -C test
```

Icarus Verilog and make are required. GitHub Actions runs the exhaustive RTL
suite. The GDS workflow uses the official GF180 flow followed by official
precheck and gate tests. Regenerate Wokwi after RTL changes with
`python scripts/sync_wokwi.py`; update the hosted demo separately.
