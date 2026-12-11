from pathlib import Path
import datetime,hashlib,json,os,subprocess,time,traceback
r=Path('/home/user/ai-toolchain-benchmark-20261208/rf')
p=Path(__file__).resolve().parent;board=r/'zynq7_rf_hls_unified_20261210'
status=p/'board_run.json'
assert not status.exists()
prior=json.loads((board/'fpga_board_guarded/board_validation.json').read_text())
assert prior['state']=='complete' and prior['matched_outputs']==2420 and prior['wns_ns']>0
bit=board/'vivado/rf_board.runs/impl_1/system_wrapper.bit'
ps=board/'vivado/rf_board.gen/sources_1/bd/system/ip/system_ps_0/ps7_init.tcl'
elf=board/'runner.elf';fixture=r/'zynq7_finn_fresh4400_20261211/fixtures.txt'
for f in (bit,ps,elf,fixture):assert f.is_file(),str(f)
rpt={'state':'running','scope':'4400 separate exploratory RadioML2016a IQ inputs on physical Zynq7 direct HLS IP; compare bit-exact against native integer proxy (previously validated against QONNX on 220 other inputs)','samples_target':4400,'batches':[],'model_bit_sha256':hashlib.sha256(bit.read_bytes()).hexdigest(),'start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
def save():
 t=status.with_suffix('.tmp');t.write_text(json.dumps(rpt,indent=2)+'\n');os.replace(t,status)
save();start=time.monotonic()
try:
 for off in range(0,4400,128):
  n=min(128,4400-off);name='batch_%04d_%03d'%(off,n);inp=p/(name+'.input.bin');out=p/(name+'.output.bin')
  pack=subprocess.run(['python3',str(board/'board_io.py'),'pack','--fixtures',str(fixture),'--input',str(inp),'--count',str(n),'--offset',str(off)],capture_output=True,text=True,check=True)
  cmd=['/tools/Xilinx/Vitis/2024.2/bin/xsdb',str(board/'run_board.tcl'),str(bit),str(ps),str(elf),str(inp),str(out),str(n)]
  t=time.monotonic()
  with (p/(name+'.xsdb.log')).open('x') as log:
   run=subprocess.run(cmd,cwd=board,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,timeout=120)
  seconds=time.monotonic()-t
  if run.returncode:raise RuntimeError('board command failed batch %s exit %s'%(name,run.returncode))
  checked=subprocess.run(['python3',str(board/'board_io.py'),'check','--fixtures',str(fixture),'--output',str(out),'--count',str(n),'--offset',str(off)],capture_output=True,text=True)
  (p/(name+'.check.json')).write_text(checked.stdout)
  if checked.returncode:raise RuntimeError('reference mismatch batch %s: %s'%(name,checked.stderr))
  d=json.loads(checked.stdout)
  assert d['samples']==n and not d['mismatches'] and d['compared_outputs']==n*11
  rpt['batches'].append({'offset':off,'count':n,'matched_outputs':n*11,'xsdb_wall_seconds':seconds,'check':name+'.check.json'})
  rpt['samples_completed']=off+n;rpt['matched_outputs']=11*(off+n);save()
 rpt['state']='completed'
except Exception as e:
 rpt.update(state='failed',error=repr(e),traceback=traceback.format_exc())
finally:
 rpt['end_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();rpt['wall_seconds']=time.monotonic()-start;save()
print(json.dumps(rpt,indent=2),flush=True)
if rpt['state']!='completed':raise SystemExit(1)
