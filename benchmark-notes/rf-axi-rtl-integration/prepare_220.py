#!/usr/bin/env python3
"""Create a 220-sample AXI regression from existing validated RF fixtures."""
from pathlib import Path
import shutil

here = Path(__file__).resolve().parent
source = here.parent / 'direct_rtl_integer8_220_20261210'
out = here / 'axi_regression_220'
out.mkdir(exist_ok=True)
inputs = [int(x) for x in (source / 'inputs.txt').read_text().split()]
expected = [int(x) for x in (source / 'expected.txt').read_text().split()]
if len(inputs) != 220*256 or len(expected) != 220*11:
    raise SystemExit('unexpected input or reference size')
with (out / 'fixtures.txt').open('w') as f:
    for k in range(220):
        f.write(' '.join(map(str, inputs[k*256:(k+1)*256])) + '\n')
        f.write(' '.join(map(str, expected[k*11:(k+1)*11])) + '\n')
for f in ['rf_axi.v', 'rf_integer8_rtl.sv']:
    shutil.copy2(here / f, out / f)
for f in here.glob('*.mem'):
    shutil.copy2(f, out / f.name)
tb = (here / 'tb_axi.sv').read_text()
for old, new in [('sample<5;', 'sample<220;'), ('#30000000;', '#600000000;'),
                 ('TEST_PASS 5 inputs, 55 outputs', 'TEST_PASS 220 inputs, 2420 outputs')]:
    if tb.count(old) != 1:
        raise SystemExit(f'unexpected testbench, cannot replace {old!r}')
    tb = tb.replace(old, new)
(out / 'tb_axi.sv').write_text(tb)
print(f'prepared {out}')
