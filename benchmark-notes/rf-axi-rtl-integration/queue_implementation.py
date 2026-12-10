#!/usr/bin/env python3
import datetime
import json
import os
from pathlib import Path
import subprocess
import time

root = Path(__file__).resolve().parent
status = root / 'board_implementation_status.json'
dependency = 314705
def write(state, **fields):
    tmp = status.with_suffix('.tmp')
    tmp.write_text(json.dumps({'state': state, 'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), **fields}, indent=2) + '\n')
    os.replace(tmp, status)
def mem_available_kib():
    for line in Path('/proc/meminfo').read_text().splitlines():
        if line.startswith('MemAvailable:'):
            return int(line.split()[1])
    raise RuntimeError('MemAvailable missing')
os.chdir(root)
while True:
    available = mem_available_kib()
    dependency_alive = Path('/proc') .joinpath(str(dependency)).exists()
    write('waiting', dependency_pid=dependency, dependency_alive=dependency_alive, mem_available_kib=available)
    if not dependency_alive and available >= 38 * 1024 * 1024:
        break
    time.sleep(30)
log = root / 'create_bd_clockfix2_console.log'
if not log.exists() or 'BD_VALIDATION_PASS' not in log.read_text():
    write('blocked', reason='block design validation did not pass')
    raise SystemExit(1)
write('running')
with (root / 'implement_bd_console.log').open('w') as output:
    result = subprocess.run(['/tools/Xilinx/Vivado/2024.2/bin/vivado','-mode','batch','-source','implement_bd.tcl','-log','implement_bd.log','-journal','implement_bd.jou'], stdout=output, stderr=subprocess.STDOUT)
transcript = (root / 'implement_bd_console.log').read_text(errors='replace')
ok = result.returncode == 0 and 'BOARD_IMPLEMENTATION_PASS' in transcript
write('complete' if ok else 'failed', exit_code=result.returncode)
raise SystemExit(0 if ok else 1)
