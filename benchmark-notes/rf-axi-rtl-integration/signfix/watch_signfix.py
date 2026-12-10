#!/usr/bin/env python3
"""Run candidate post-synthesis test after successful timed OOC synthesis."""
import json
from pathlib import Path
import subprocess
import time
root=Path(__file__).resolve().parent
project=root.parent.parent
status=project/'timing/rf_signfix_synth.json'
while True:
    if status.exists():
        state=json.loads(status.read_text()).get('state')
        if state=='failed': raise SystemExit('signfix synthesis failed')
        if state=='completed': break
    time.sleep(10)
if 'SIGNFIX_SYNTH_PASS' not in (root/'synth_console.log').read_text():
    raise SystemExit('missing synthesis success marker')
raise SystemExit(subprocess.run(['python3',str(project/'timing/timed_stage.py'),
    '--run-id','rf-signfix','--stage','post-synthesis-xsim',
    '--record',str(project/'timing/rf_signfix_post_synth.json'),
    '--log',str(project/'timing/rf_signfix_post_synth.log'),
    '--cwd',str(root),'--','bash','signfix_post_synth.sh'],cwd=root).returncode)
