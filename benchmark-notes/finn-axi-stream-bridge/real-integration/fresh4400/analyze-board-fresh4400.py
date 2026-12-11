from pathlib import Path
import json,time,struct,os,statistics,numpy as np
r=Path('/home/user/ai-toolchain-benchmark-20261208/rf');p=Path(__file__).resolve().parent
record=p/'board_metrics_4400.json'
def write(obj):
 tmp=record.with_suffix('.tmp');tmp.write_text(json.dumps(obj,indent=2)+'\n');os.replace(tmp,record)
def live():
 try:
  a=Path('/proc/100579');return a.joinpath('stat').read_text().split()[2]!='Z' and b'timed_stage.py' in a.joinpath('cmdline').read_bytes()
 except FileNotFoundError:return False
write({'state':'waiting','scope':'physical FINN 4400-sample batch analysis; not training-independent dataset'})
while live():time.sleep(15)
try:
 state=json.loads((p/'board_run.json').read_text())
 if state['state']!='completed' or state.get('samples_completed')!=4400 or state.get('matched_outputs')!=48400:
  write({'state':'not_started','reason':'board job did not complete and pass','board_status':state});raise SystemExit(1)
 frames=[]
 for b in state['batches']:
  raw=(p/('batch_%04d_%03d.output.bin'%(b['offset'],b['count']))).read_bytes()
  assert len(raw)==b['count']*60
  frames.extend(struct.iter_unpack('<15i',raw))
 arr=np.array(frames,dtype=np.int64);assert arr.shape==(4400,15)
 y=np.load(r/'legacy13_fresh4400.npz');truth=y['y'];fp=y['fp32']
 pred=arr[:,:11].argmax(1);cpu_ref=fp.argmax(1);cycles=arr[:,11];assert np.all(cycles>0)
 phases=arr[:,12:15];assert (phases>0).all()
 categories=[]
 for snr in sorted(set(y['snr'])):
  mask=y['snr']==snr
  categories.append({'snr_db':int(snr),'n':int(mask.sum()),'fp32_correct':int(np.sum(cpu_ref[mask]==truth[mask])),'board_correct':int(np.sum(pred[mask]==truth[mask])),'fp32_agree':int(np.sum(pred[mask]==cpu_ref[mask]))})
 result={'state':'completed','scope':'physical FINN RF model, new 4400 RadioML2016a samples; different quantization than FP32 and Vitis AI; data in same corpus as training','samples':len(arr),'matched_integer_outputs_against_native_proxy':state['matched_outputs'],'fp32_correct':int(np.sum(cpu_ref==truth)),'board_correct':int(np.sum(pred==truth)),'board_fp32_agree':int(np.sum(pred==cpu_ref)),'wrapper_cycles_median':float(np.median(cycles)),'wrapper_cycles_min':int(cycles.min()),'wrapper_cycles_max':int(cycles.max()),'cpu_input_compute_output_cycles_medians':[float(np.median(phases[:,i])) for i in range(3)],'clock_caveat':'configured 25MHz FPGA, 650MHz CPU; clocks and PMU not independently calibrated; cache and MMU disabled','board_run_wall_seconds':state['wall_seconds'],'per_snr':categories}
 write(result);print(json.dumps(result),flush=True)
except Exception as e:
 write({'state':'failed','error':repr(e)});raise
