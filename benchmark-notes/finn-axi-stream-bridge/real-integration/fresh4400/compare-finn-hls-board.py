from pathlib import Path
import json,struct,hashlib,numpy as np
r=Path('/home/user/ai-toolchain-benchmark-20261208/rf');paths={'FINN':r/'zynq7_finn_fresh4400_20261211','HLS':r/'zynq7_hls_fresh4400_20261211'}
q=json.loads((paths['FINN']/'qonnx_all4400_result.json').read_text());assert q['state']=='completed' and q['matched_outputs']==48400
raws={};hashes={};summary={}
for name,p in paths.items():
 s=json.loads((p/'board_run.json').read_text());assert s['state']=='completed' and s['matched_outputs']==48400
 frames=[]
 for b in s['batches']:
  stem='batch_%04d_%03d'%(b['offset'],b['count'])
  inp=(p/(stem+'.input.bin')).read_bytes();digest=hashlib.sha256(inp).hexdigest()
  if b['offset'] in hashes:assert hashes[b['offset']]==digest
  else:hashes[b['offset']]=digest
  o=(p/(stem+'.output.bin')).read_bytes();assert len(o)==b['count']*60;frames.extend(struct.iter_unpack('<15i',o))
 a=np.array(frames,dtype=np.int64);assert a.shape==(4400,15);raws[name]=a[:,:11]
 phase=a[:,12:15];assert (phase>0).all()
 summary[name]={'end_to_end_median_cpu_cycles':float(np.median(phase.sum(axis=1))),'phase_median_cpu_cycles':[float(np.median(phase[:,i])) for i in range(3)],
 'end_to_end_nominal_median_ms_650MHz':float(np.median(phase.sum(axis=1)))/650000.0,
 'fpga_wrapper_counter_cycles':None if not np.any(a[:,11]) else float(np.median(a[:,11])),
 'board_command_wall_seconds':s['wall_seconds'],'bitstream_sha256':s['model_bit_sha256']}
assert np.array_equal(raws['FINN'],raws['HLS'])
d=np.load(r/'legacy13_fresh4400.npz');pred=raws['FINN'].argmax(1)
out={'scope':'two physical board designs, identical 4400 RF frames, same integer reference; direct FPGA outputs checked against each other','samples':4400,'exact_integer_output_values':48400,'finn_hls_exact':True,
'board_correct':int(np.sum(pred==d['y'])),'fp32_correct':int(np.sum(d['fp32'].argmax(1)==d['y'])),'fp32_class_agreement':int(np.sum(pred==d['fp32'].argmax(1))),
'input_batch_sha256':hashes,'timing':summary,'caveats':['CPU 650MHz and FPGA 25MHz configured, not independently calibrated; PMU uncalibrated; caches and MMU disabled.','Different AXI write counts, buffering and arithmetic architectures; per-frame time includes AXI phases but excludes JTAG, pre/postprocessing.','FP32 is differently quantized; held-out frames are from same RadioML corpus.','Agent development time was not independently measured.']}
(r/'finn_hls_board_fresh4400_comparison_20261211.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
