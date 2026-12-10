#!/usr/bin/env python3
"""Generate isolated signed-input hypothesis without modifying original RTL."""
from pathlib import Path
import shutil
root=Path(__file__).resolve().parent
out=root.parent/'zynq7_rf_signfix_20261210'
out.mkdir(exist_ok=False)
for name in ['rf_axi.v','tb_axi.sv','fixtures.txt']:
    shutil.copy2(root/name,out/name)
for f in root.glob('*.mem'): shutil.copy2(f,out/f.name)
source=(root/'rf_integer8_rtl.sv').read_text()
replacements=[
 ('logic signed [15:0] inp [0:255], head [0:1023], act [0:1023], branch [0:1023];',
  'logic signed [7:0] inp [0:255];\n    logic signed [15:0] head [0:1023], act [0:1023], branch [0:1023];'),
 ('0: source_value = inp[channel*128+p];',
  '0: source_value = {{8{inp[channel*128+p][7]}}, inp[channel*128+p][7:0]};'),
 ('inp[in_addr] <= {{8{in_data[7]}}, in_data};', 'inp[in_addr] <= in_data;')]
for old,new in replacements:
    if source.count(old)!=1: raise SystemExit('source changed: '+old)
    source=source.replace(old,new)
(out/'rf_integer8_rtl.sv').write_text(source)
print('Prepared',out)
