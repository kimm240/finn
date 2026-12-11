from pathlib import Path
import json,re,datetime
r=Path('/home/user/ai-toolchain-benchmark-20261208/rf')
paths={'FINN':'zynq7_finn_axi_retry_20261211','direct_HLS':'zynq7_rf_hls_unified_20261210','direct_RTL':'zynq7_rf_signfix_20261210'}
out={}
for name,folder in paths.items():
 p=r/folder;board=json.loads((p/'fpga_board_guarded/board_validation.json').read_text())
 assert board['state']=='complete' and board['matched_outputs']==2420
 perf=json.loads((p/'fpga_board_guarded/same_board_comparison.json').read_text())
 assert perf['samples']==220 and perf['matched_outputs_each']==2420 and perf['fpga_clock_mhz_configured']==25
 log=(p/'implement_guarded.log').read_text()
 assert 'BOARD_IMPLEMENTATION_PASS' in log
 def value(key):
  z=re.findall(r'^'+key+r' ([0-9.]+)$',log,re.M);assert len(z)==1,(key,z)
  return float(z[0])
 util=(p/'utilization_guarded.rpt').read_text()
 def cells(label):
  x=re.search(r'^\|\s*'+re.escape(label)+r'\s*\|\s*([0-9.]+)\s*\|',util,re.M)
  assert x,label;return float(x.group(1))
 out[name]={'board_samples':220,'matched_integer_outputs':2420,'LUT':int(cells('Slice LUTs')),'FF':int(cells('Slice Registers')),
 'DSP':int(cells('DSPs')),'BRAM_tiles':cells('Block RAM Tile'),'wns_ns':board['wns_ns'],
 'synthesis_wall_seconds':value('SYNTH_WALL_SECONDS'),'implementation_through_bitstream_wall_seconds':value('IMPL_WALL_SECONDS'),
 'system_invocation_wall_seconds':json.loads((p/'board_implementation_guarded.json').read_text())['elapsed_wall_seconds'],
 'end_to_end_nominal_median_ms':perf['fpga_total_nominal_ms']['median'],
 'end_to_end_nominal_p95_ms':perf['fpga_total_nominal_ms']['p95_nearest_rank'],
 'accelerator_counter_cycles':None if perf['fpga_compute_wrapper_cycles'] is None else perf['fpga_compute_wrapper_cycles']['median'],
 'agent_development_seconds':None}
data={'generated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'scope':'whole routed PS/AXI/accelerator system on same Arty Z7-20, same RF integer model and 220 matched inputs',
 'caveats':['Board LUT/FF/DSP/BRAM include the integrated infrastructure; design interfaces and buffering differ.','Vivado synth and implementation wall times use separate commands/sessions under different host loads and exclude model creation and prior RTL generation. Implementation includes bitstream generation.','650MHz CPU and 25MHz FPGA configured; clocks and PMU not independently calibrated; caches/MMU off. Per-inference time includes CPU AXI transfers, excludes JTAG and preprocessing/postprocessing.','Agent development time is not recorded; no comparison of developer productivity can be drawn.'],
 'paths':out}
(r/'same_board_three_path_system_summary_20261211.json').write_text(json.dumps(data,indent=2)+'\n');print(json.dumps(data,indent=2))
