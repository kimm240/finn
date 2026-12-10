#!/usr/bin/env python3
"""Serial board implementation with memory-pressure suspension and timing."""
import datetime
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import time

root = Path(__file__).resolve().parent
os.chdir(root)
status = root / 'board_implementation_guarded.json'
if status.exists() or (root / 'implement_guarded_console.log').exists():
    raise SystemExit('refusing to overwrite existing guarded run')
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def available():
    return int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))
def save():
    data['updated_utc'] = utc()
    tmp = status.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, indent=2) + '\n')
    os.replace(tmp, status)
data = {'state':'waiting', 'enqueued_utc':utc(), 'min_start_kib':24*1024*1024,
        'pause_below_kib':16*1024*1024, 'resume_above_kib':20*1024*1024,
        'memory_events':[], 'scope':'whole Vivado project synthesis and implementation; excludes previous development and queue'}
save()
while available() < data['min_start_kib']:
    data['available_kib'] = available(); save(); time.sleep(10)
if 'BD_VALIDATION_PASS' not in (root/'create_bd_clockfix2_console.log').read_text():
    data.update(state='failed', error='block design validation did not pass'); save(); raise SystemExit(1)
start = time.monotonic()
before = resource.getrusage(resource.RUSAGE_CHILDREN)
data.update(state='running', started_utc=utc(), start_available_kib=available())
with (root/'implement_guarded_console.log').open('xb') as log:
    proc = subprocess.Popen(['/tools/Xilinx/Vivado/2024.2/bin/vivado','-mode','batch',
        '-source','implement_guarded.tcl','-log','implement_guarded.log','-journal','implement_guarded.jou'],
        stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
    data['pid']=proc.pid; save(); paused=False; paused_start=0; suspended=0
    while proc.poll() is None:
        mem = available(); data['available_kib']=mem
        if not paused and mem < data['pause_below_kib']:
            try: os.killpg(proc.pid, signal.SIGSTOP)
            except ProcessLookupError: break
            paused=True; paused_start=time.monotonic()
            data['memory_events'].append({'state':'paused','utc':utc(),'available_kib':mem})
        elif paused and mem > data['resume_above_kib']:
            try: os.killpg(proc.pid, signal.SIGCONT)
            except ProcessLookupError: break
            suspended += time.monotonic()-paused_start; paused=False
            data['memory_events'].append({'state':'resumed','utc':utc(),'available_kib':mem})
        data['state']='paused_memory' if paused else 'running'; save(); time.sleep(3)
    if paused:
        try: os.killpg(proc.pid, signal.SIGCONT)
        except ProcessLookupError: pass
        suspended += time.monotonic()-paused_start
    rc=proc.wait()
after = resource.getrusage(resource.RUSAGE_CHILDREN)
transcript=(root/'implement_guarded_console.log').read_text(errors='replace')
ok=rc==0 and 'BOARD_IMPLEMENTATION_PASS' in transcript
data.update(state='complete' if ok else 'failed', exit_code=rc, ended_utc=utc(),
            elapsed_wall_seconds=time.monotonic()-start, memory_paused_seconds=suspended,
            child_user_cpu_seconds=after.ru_utime-before.ru_utime,
            child_system_cpu_seconds=after.ru_stime-before.ru_stime)
save()
raise SystemExit(0 if ok else 1)
