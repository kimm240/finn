from pathlib import Path
import datetime,json,os,subprocess,time,traceback
base=Path('/home/user/ai-toolchain-benchmark-20261208');r=base/'rf'
status=base/'timing/direct_hls_rtl_fresh4400_queue.json'
assert not status.exists()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
d={'state':'waiting_finn','enqueued_utc':now(),'scope':'sequential direct HLS then direct RTL physical RF board runs after full FINN board success; shared 4400 fixtures','stages':[]}
def save():
 temp=status.with_suffix('.tmp');temp.write_text(json.dumps(d,indent=2)+'\n');os.replace(temp,status)
def live(pid):
 try:
  p=Path('/proc/'+str(pid));return p.joinpath('stat').read_text().split()[2]!='Z' and b'timed_stage.py' in p.joinpath('cmdline').read_bytes()
 except FileNotFoundError:return False
save()
try:
 while live(100579):time.sleep(10)
 fin=json.loads((r/'zynq7_finn_fresh4400_20261211/board_run.json').read_text())
 if fin.get('state')!='completed' or fin.get('samples_completed')!=4400 or fin.get('matched_outputs')!=48400:
  d.update(state='not_started',reason='preceding FINN board verification did not pass',finn_state=fin.get('state'));save();raise SystemExit(1)
 for mode in ('hls','rtl'):
  d.update(state='running_'+mode,started_utc=now());save()
  script=r/('zynq7_'+mode+'_fresh4400_20261211')/'run_board_fresh4400.py'
  command=['python3','timing/timed_stage.py','--run-id','direct-'+mode+'-fresh4400','--stage','physical-board-batches','--record','timing/direct_'+mode+'_fresh4400.json','--log','timing/direct_'+mode+'_fresh4400.log','--','python3',str(script)]
  start=time.monotonic();proc=subprocess.run(command,cwd=base,stdin=subprocess.DEVNULL)
  p=r/('zynq7_'+mode+'_fresh4400_20261211')/'board_run.json'
  report=json.loads(p.read_text()) if p.exists() else {}
  d['stages'].append({'mode':mode,'exit_code':proc.returncode,'launcher_wall_seconds':time.monotonic()-start,'result_state':report.get('state'),'samples_completed':report.get('samples_completed'),'matched_outputs':report.get('matched_outputs')});save()
  if proc.returncode or report.get('state')!='completed' or report.get('matched_outputs')!=48400:
   d.update(state='failed',reason=mode+' board run did not pass');save();raise SystemExit(1)
 d.update(state='completed',ended_utc=now());save()
except Exception as e:
 d.update(state='failed',error=repr(e),traceback=traceback.format_exc());save();raise
