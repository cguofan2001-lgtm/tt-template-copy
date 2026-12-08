"""Run RTL Cocotb tests without make (Windows/Linux). Requires Icarus on PATH."""
from pathlib import Path
from cocotb_tools.runner import get_runner

root = Path(__file__).resolve().parents[1]
runner = get_runner('icarus')
runner.build(sources=[root / 'src/project.v', root / 'test/tb.v'],
             hdl_toplevel='tb', build_dir=root / 'test/sim_build/runner',
             always=True, timescale=('1ns', '1ps'))
runner.test(hdl_toplevel='tb', test_module='test', test_dir=root / 'test')
