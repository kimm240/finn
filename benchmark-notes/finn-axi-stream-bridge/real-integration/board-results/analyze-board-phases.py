from pathlib import Path
import json,statistics,hashlib
r=Path('/home/user/ai-toolchain-benchmark-20261208/rf')
paths={'FINN':'zynq7_finn_axi_retry_20261211','direct_HLS':'zynq7_rf_hls_unified_20261210','direct_RTL':'zynq7_rf_signfix_20261210'}
batches=[('batch_0_128',128),('batch_128_92',92)]
hashes={};result={}
for name,folder in paths.items():
 p=r/folder/'fpga_board_guarded';validation=json.loads((p/'board_validation.json').read_text());assert validation['state']=='complete'
 c=json.loads((p/'same_board_comparison.json').read_text());assert c['samples']==220 and c['matched_outputs_each']==2420
 assert c['cpu_clock_mhz_configured']==650 and c['fpga_clock_mhz_configured']==25
 rows=[]
 for batch,n in batches:
  d=json.loads((p/(batch+'.check.json')).read_text())
  assert d['samples']==n and not d['mismatches'] and d['compared_outputs']==11*n
  block=d['cpu_phase_cycles_input_compute_output'];assert len(block)==n and all(len(a)==3 and min(a)>0 for a in block)
  rows.extend(block);h=hashlib.sha256((p/(batch+'.input.bin')).read_bytes()).hexdigest()
  if batch in hashes:assert hashes[batch]==h
  else:hashes[batch]=h
 assert len(rows)==220
 phases={}
 for i,key in enumerate(('input_write','start_poll','output_read')):
  v=[row[i] for row in rows]
  med=statistics.median(v)
  phases[key]={'median_cpu_cycles':med,'median_nominal_ms_650MHz':med/650000.0,'min_cpu_cycles':min(v),'max_cpu_cycles':max(v)}
 totals=[sum(a) for a in rows]
 med=statistics.median(totals)
 assert med==c['fpga_total_cpu_cycles']['median']
 result[name]={'phases':phases,'sum_per_sample_median_cpu_cycles':med,'sum_per_sample_median_nominal_ms':med/650000.0,
 'core_counter_fpga_cycles':c['fpga_compute_wrapper_cycles'],'input_axi_writes_per_sample':64 if name=='direct_HLS' else 256}
out={'scope':'same 220 bit-identical integer inputs, same Arty Z7-20 and model weights; physical board per-phase CPU PMU counts',
 'caveats':['Nominal configured CPU 650MHz and FPGA 25MHz, clocks/PMU not independently calibrated.',
 'Bare metal caches and MMU disabled; not representative of optimized Linux CPU baseline.',
 'Input phase includes software packing where used and barriers; start_poll includes accelerator execution and polling; output phase includes register reads and barriers.',
 'FINN/direct RTL use 256 32-bit AXI writes each carrying one input byte, HLS packs four input bytes into each of 64 writes; output counter reads differ.',
 'JTAG, input quantization, preprocessing and postprocessing excluded. Stage median sums can differ from median of per-sample totals.'],
 'input_sha256':hashes,'results':result}
(r/'board_phase_breakdown_20261211.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
