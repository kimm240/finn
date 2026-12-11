from pathlib import Path
import json,datetime
r=Path('/home/user/ai-toolchain-benchmark-20261208/rf')
def read(path):return json.loads((r/path).read_text())
def live(pid,fragment):
 try:
  p=Path('/proc')/str(pid);return p.joinpath('stat').read_text().split()[2]!='Z' and fragment in p.joinpath('cmdline').read_bytes().decode(errors='replace')
 except (FileNotFoundError,ProcessLookupError):return False
systems=read('same_board_three_path_system_summary_20261211.json')['paths']
board={}
for n,folder in [('FINN','zynq7_finn_fresh4400_20261211'),('direct HLS','zynq7_hls_fresh4400_20261211'),('direct RTL','zynq7_rtl_fresh4400_20261211')]:
 path=r/folder/'board_run.json';d=json.loads(path.read_text()) if path.exists() else {};board[n]=d
c=read('hls4ml_rf_compiler_static_20261211/csim_result.json')
base='running' if live(4668,'clang') else 'not verified live'
patched='running' if live(18785,'clang') else 'not verified live'
scale='running' if live(13649,'clang') else 'not verified live'
lines=['# RF ResNet full-model path snapshot',
 '','Generated UTC: '+datetime.datetime.now(datetime.timezone.utc).isoformat(),
 '','Same quantized RF model/weights and Zynq-7 part for FINN/direct HLS/direct RTL/hls4ml/ScaleHLS unless explicitly stated. Vitis AI uses an equivalent Conv2D float model and different quantization. A running process is not a result.','',
 '| Path | Highest verified scope | Physical board outputs | Routed system LUT/FF/DSP/BRAM | CPU-AXI median |',
 '|---|---|---|---|---|']
for name,key in [('FINN','FINN'),('direct HLS','direct_HLS'),('direct RTL','direct_RTL')]:
 d=systems[key];b=board[name];state=b.get('state','not started');state=(state+' (process not verified live)' if state=='running' and not live(100579 if name=='FINN' else 104063,'python') else state);n=b.get('samples_completed',0);matched=b.get('matched_outputs',0)
 lines.append('| '+name+' | 220/220 historical board inputs; 2,420 exact scores | fresh 4,400: '+state+', '+str(n)+' inputs / '+str(matched)+' scores | '+str(d['LUT'])+'/'+str(d['FF'])+'/'+str(d['DSP'])+'/'+str(d['BRAM_tiles'])+' | '+format(d['end_to_end_nominal_median_ms'],'.4f')+' ms on earlier 220 |')
lines.extend(['| hls4ml experimental | compiler-generated static-transpose C simulation '+str(c['matched'])+'/'+str(c['total'])+' scores; no full-model RTL | no board result | not measured | not measured |',
 '| ScaleHLS experimental | generated native C++ 2,420/2,420 on 220 inputs and 352/352 synthetic scores; HLS C simulation 55/55 | no board result | not measured | not measured |',
 '| Vitis AI 1.3 DPU B512 | equivalent Conv2D model compiled; 2 DPU partitions plus CPU pool/output; max-range host fake quant 1,177/4,400 labels | no DPU execution | no valid DPU synth | not measured |',
 '',
 'Processes: hls4ml RF with original transpose HLS '+base+'; manually specialized static-transpose RF HLS '+patched+'; ScaleHLS RF HLS '+scale+'. The compiler-generated static version is queued separately. HLS C simulation is not RTL cosimulation or physical inference.',
 '',
 ('All three physical designs completed 4,400 inputs and their 48,400 scores were directly compared equal; full QONNX reference also matched.' if board['direct RTL'].get('state')=='completed' and board['direct RTL'].get('matched_outputs')==48400 and read('board_fresh4400_all_paths_20261211.json').get('all_48400_integer_outputs_identical') else 'FINN and direct HLS completed 4,400 physical inputs and were directly compared equal; direct RTL is pending. Full QONNX reference matched the same 48,400 scores.')+' FP32 accuracy is 1,304/4,400; matching integer boards score 1,260/4,400.',
 '',
 'Resource values are whole routed systems including AXI infrastructure and non-identical buffering. CPU/AXI time excludes JTAG/preprocessing/postprocessing; caches/MMU disabled; configured CPU 650MHz and FPGA 25MHz and PMU not independently calibrated. Vitis AI quantizer is host simulation and uses a different quantization; no DPU timing/resource claims. The 4,400 RadioML inputs are outside the original train/validation selection but from the same corpus.',
 '',
 'Agent development times were not independently recorded. Build/queue/simulation times are not a substitute. See same_board_three_path_system_summary_20261211.json, finn_hls_board_fresh4400_comparison_20261211.json, finn_board_vai_host_same4400_20261211.json, and each path directory for supporting evidence.'])
out=r/'RF_FULL_MODEL_LIVE_SNAPSHOT.md';out.write_text('\n'.join(lines)+'\n');print('wrote',out)
