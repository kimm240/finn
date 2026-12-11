#!/usr/bin/env python3
"""After a successful timed implementation, validate RF hardware outputs."""
import datetime
import json
import os
from pathlib import Path
import re
import subprocess
import time

root=Path(__file__).resolve().parent
project=root.parent.parent
out=root/'fpga_board_guarded'
out.mkdir(exist_ok=True)
status=out/'board_validation.json'
if status.exists(): raise SystemExit('existing board-validation record: refusing to overwrite')
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
data={'state':'waiting_implementation','enqueued_utc':utc(),
      'scope':'actual FINN RF board outputs for 220 reference inputs in 128/92 batches; JTAG host wall times include fixed 10s waits'}
def save():
    data['updated_utc']=utc()
    tmp=status.with_suffix('.tmp'); tmp.write_text(json.dumps(data,indent=2)+'\n'); os.replace(tmp,status)
def fail(message):
    data.update(state='failed',error=message,ended_utc=utc());save();raise SystemExit(message)
save()
build=root/'board_implementation_guarded.json'
while True:
    if build.exists():
        b=json.loads(build.read_text())
        if b.get('state')=='complete': break
        if b.get('state')=='failed': fail('system implementation failed; no board programming attempted')
    time.sleep(10)
report=root/'timing_guarded.rpt'
bit=root/'vivado/rf_board.runs/impl_1/system_wrapper.bit'
ps=root/'vivado/rf_board.gen/sources_1/bd/system/ip/system_ps_0/ps7_init.tcl'
runner=root/'runner.elf'
for f in [report,bit,ps,runner]:
    if not f.is_file(): fail('missing required implementation artifact: '+str(f))
text=report.read_text(errors='replace')
match=re.search(r'WNS\(ns\).*?\n\s*-+[^\n]*\n\s*([-+]?\d+(?:\.\d+)?)\s+([-+]?\d+(?:\.\d+)?)\s+(\d+)\s+(\d+)',text,re.S)
if not match: fail('cannot parse timing report WNS and endpoint count')
wns=float(match.group(1)); endpoints=int(match.group(4))
if wns < 0 or endpoints == 0 or 'All user specified timing constraints are met.' not in text:
    fail('timing report does not show a nonnegative constrained setup result')
data.update(state='waiting_jtag',wns_ns=wns,setup_endpoints=endpoints,validated_utc=utc());save()
while subprocess.run(['pgrep','-x','xsdb'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0:
    time.sleep(10)
data.update(state='running',started_utc=utc(),batches=[]);save()
for offset,count in [(0,128),(128,92)]:
    batch=out/f'batch_{offset}_{count}'
    inp=batch.with_suffix('.input.bin'); result=batch.with_suffix('.output.bin')
    if any(x.exists() for x in [inp,result,batch.with_suffix('.timing.json'),batch.with_suffix('.log'),batch.with_suffix('.check.json')]):
        fail('batch artifacts already exist: '+str(batch))
    cmd=['python3',str(root/'board_io.py'),'pack','--fixtures',str(root/'axi_regression_220/fixtures.txt'),
         '--offset',str(offset),'--count',str(count),'--input',str(inp)]
    if subprocess.run(cmd,cwd=root,stdout=subprocess.DEVNULL).returncode: fail('fixture packing failed')
    record=batch.with_suffix('.timing.json'); log=batch.with_suffix('.log')
    timed=['python3',str(project/'timing/timed_stage.py'),'--run-id','rf-finn-axi-board',
           '--stage',f'batch-{offset}-{count}','--record',str(record),'--log',str(log),
           '--cwd',str(root),'--','/tools/Xilinx/Vitis/2024.2/bin/xsdb','run_board.tcl',
           str(bit),str(ps),str(runner),str(inp),str(result),str(count)]
    proc=subprocess.run(timed,cwd=root,stdout=subprocess.DEVNULL)
    if proc.returncode: fail('JTAG/ARM batch failed; inspect '+str(log))
    with log.open() as f:
        if f'BOARD_TRANSFER_OK {count}' not in f.read(): fail('missing terminal JTAG success marker')
    check=batch.with_suffix('.check.json')
    with check.open('x') as f:
        rc=subprocess.run(['python3',str(root/'board_io.py'),'check','--fixtures',str(root/'axi_regression_220/fixtures.txt'),
             '--output',str(result),'--offset',str(offset),'--count',str(count)],cwd=root,stdout=f).returncode
    if rc: fail('FPGA output mismatch or malformed output; inspect '+str(check))
    checked=json.loads(check.read_text())
    data['batches'].append({'offset':offset,'count':count,'check':str(check),'timing':str(record),
                            'cpu_counter_nonzero':checked['all_cpu_phase_counts_nonzero']});save()
data.update(state='complete',ended_utc=utc(),matched_outputs=220*11);save()
