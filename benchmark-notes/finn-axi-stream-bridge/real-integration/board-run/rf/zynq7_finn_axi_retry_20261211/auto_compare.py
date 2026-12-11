#!/usr/bin/env python3
"""Wait for actual board validation and produce an evidence-gated comparison."""
import json
from pathlib import Path
import subprocess
import time
root=Path(__file__).resolve().parent
board=root/'fpga_board_guarded'
status=board/'board_validation.json'
while not status.exists(): time.sleep(10)
while True:
    result=json.loads(status.read_text())
    if result.get('state')=='failed': raise SystemExit('board validation failed; comparison not generated')
    if result.get('state')=='complete': break
    time.sleep(10)
output=board/'same_board_comparison.json'
raise SystemExit(subprocess.run(['python3',str(root/'compare_board_runs.py'),
    '--cpu',str(root.parent/'zynq7_rf_signfix_20261210'/'cpu_baseline'),'--fpga',str(board),'--output',str(output)],cwd=root).returncode)
