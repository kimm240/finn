from pathlib import Path
import os,time,json,hashlib,struct,datetime,numpy as np
base=Path('/home/user/ai-toolchain-benchmark-20261208');r=base/'rf';record=r/'board_fresh4400_all_paths_20261211.json'
def save(d):
 temp=record.with_suffix('.tmp');temp.write_text(json.dumps(d,indent=2)+'\n');os.replace(temp,record)
def alive():
 try:
  p=Path('/proc/104063');return p.joinpath('stat').read_text().split()[2]!='Z' and b'queue_direct_hls_rtl_fresh4400' in p.joinpath('cmdline').read_bytes()
 except FileNotFoundError:return False
save({'state':'waiting','scope':'compare three physical Zynq7 RF designs on 4400 inputs; all runs must complete'})
while alive():time.sleep(15)
try:
 status=json.loads((base/'timing/direct_hls_rtl_fresh4400_queue.json').read_text())
 if status.get('state')!='completed':save({'state':'not_started','reason':'one or more board runs did not pass','queue_state':status.get('state')});raise SystemExit(1)
 names={'FINN':'zynq7_finn_fresh4400_20261211','direct_HLS':'zynq7_hls_fresh4400_20261211','direct_RTL':'zynq7_rtl_fresh4400_20261211'}
 dataset=np.load(r/'legacy13_fresh4400.npz');truth=dataset['y'];fp=dataset['fp32'].argmax(1)
 hash_by_offset={};reference=None;result={}
 for name,folder in names.items():
  p=r/folder;report=json.loads((p/'board_run.json').read_text())
  assert report['state']=='completed' and report['matched_outputs']==48400
  frames=[]
  for b in report['batches']:
   stem='batch_%04d_%03d'%(b['offset'],b['count'])
   digest=hashlib.sha256((p/(stem+'.input.bin')).read_bytes()).hexdigest()
   if b['offset'] in hash_by_offset:assert hash_by_offset[b['offset']]==digest
   else:hash_by_offset[b['offset']]=digest
   raw=(p/(stem+'.output.bin')).read_bytes();assert len(raw)==b['count']*60
   frames.extend(struct.iter_unpack('<15i',raw))
  a=np.array(frames,dtype=np.int64);assert a.shape==(4400,15)
  if reference is None:reference=a[:,:11].copy()
  else:assert np.array_equal(reference,a[:,:11])
  pred=a[:,:11].argmax(1); phases=a[:,12:15]
  assert np.all(phases>0)
  result[name]={'samples':len(a),'correct':int(np.sum(pred==truth)),'fp32_agree':int(np.sum(pred==fp)),'phase_median_cpu_cycles':[float(np.median(phases[:,i])) for i in range(3)],'end_to_end_cpu_cycle_median':float(np.median(phases.sum(axis=1))),'fpga_counter_median_cycles':None if not np.any(a[:,11]) else float(np.median(a[:,11])),'board_command_wall_seconds':report['wall_seconds']}
 save({'state':'completed','scope':'4400 RadioML2016a frames outside original 100 rows per stratum, same corpus; actual board outputs for FINN, direct HLS and direct RTL','fp32_correct':int(np.sum(fp==truth)),'all_48400_integer_outputs_identical':True,'results':result,'caveat':'different IP implementations and interfaces; CPU cache/MMU disabled; nominal clocks and PMU uncalibrated; board wall includes JTAG and fixed waits; no direct agent development measurement'})
except Exception as e:
 save({'state':'failed','error':repr(e)});raise
