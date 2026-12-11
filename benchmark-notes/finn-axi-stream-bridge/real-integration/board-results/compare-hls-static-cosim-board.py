from pathlib import Path
import json,re,xml.etree.ElementTree as E
root=Path('/home/user/ai-toolchain-benchmark-20261208/rf/zynq7_rf_hls_unified_20261210')
rp=root/'rf_integer8/hls'
xml=E.parse(rp/'syn/report/rf_integer8_csynth.xml').getroot()
node=xml.find('PerformanceEstimates/SummaryOfOverallLatency')
est=int(node.findtext('Average-caseLatency'))
text=(rp/'sim/report/rf_integer8_cosim.rpt').read_text()
match=re.search(r'\|\s*Verilog\s*\|\s*Pass\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|',text)
assert match
lo,avg,hi=map(int,match.groups())
cosimlog=(root/'cosim.log').read_text()
assert 'PASS: 5 samples, all 55 integer outputs matched QONNX' in cosimlog
assert 'rf_integer8/hls/impl/ip' in (root/'create_hls_bd.tcl').read_text()
b=json.loads((root/'fpga_board_guarded/same_board_comparison.json').read_text())
assert b['samples']==220 and b['matched_outputs_each']==2420 and b['fpga_clock_mhz_configured']==25
r={'scope':'same direct HLS RF model and Zynq7 target; HLS schedule estimate vs 5 input XSim C/RTL; board system time is separate boundary',
'estimated_cycles':est,'cosim_min_cycles':lo,'cosim_avg_cycles':avg,'cosim_max_cycles':hi,
'estimate_minus_cosim_average_cycles':est-avg,'estimate_relative_to_cosim_average_percent':100*(est/avg-1),
'cosim_nominal_average_ms_at_25MHz':avg/25000,'board_CPU_AXI_FPGA_CPU_median_ms':b['fpga_total_nominal_ms']['median'],
'board_actual_kernel_cycles':None,'cosim_inputs':5,'cosim_exact_integer_outputs':55,'board_inputs':220,'board_exact_integer_outputs':2420,
'caveat':'Co-sim uses simulated AXI memory and its own transaction accounting. Board timing includes CPU and AXI transfer while HLS estimate and RTL co-sim are kernel transaction timings, and use different sample sets. Clock nominal, PMU not independently calibrated, caches/MMU disabled. Board has no accelerator cycle counter; do not present board system cycles as HLS kernel cycles.'}
(root/'static_cosim_board_compare_20261211.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
