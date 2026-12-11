from pathlib import Path
import json,hashlib,datetime
root=Path('/home/user/ai-toolchain-benchmark-20261208/rf')
build=root/'finn/output_integer8_zynq25_20261210'
net=json.loads((build/'report/estimate_network_performance.json').read_text())
board=root/'zynq7_finn_axi_retry_20261211'
b=json.loads((board/'fpga_board_guarded/same_board_comparison.json').read_text())
v=json.loads((board/'fpga_board_guarded/board_validation.json').read_text())
assert 'output_integer8_zynq25_20261210/stitched_ip/ip' in (board/'create_bd.tcl').read_text()
assert b['samples']==220 and b['matched_outputs_each']==2420 and v['matched_outputs']==2420
assert b['fpga_clock_mhz_configured']==25 and b['fpga_compute_wrapper_cycles']['min']==b['fpga_compute_wrapper_cycles']['max']
est=net['critical_path_cycles'];actual=b['fpga_compute_wrapper_cycles']['median']
result={'scope':'same RF quantized model, same Zynq-7 stitched IP; analytic graph estimate versus board wrapper command-to-final-output cycle count',
'estimate_cycles':est,'measured_wrapper_cycles':actual,'static_over_measured_ratio':est/actual,
'static_minus_measured_cycles':est-actual,'static_over_measured_percent':100*(est/actual-1),
'estimate_nominal_ms_at_25mhz':est/25000,'measured_nominal_ms_at_25mhz':actual/25000,
'board_full_cpu_to_fpga_to_cpu_nominal_median_ms':b['fpga_total_nominal_ms']['median'],
'slow_node_cycles':net['max_cycles'],'analytic_throughput_fps':net['estimated_throughput_fps'],
'samples':220,'same_integer_outputs':2420,
'method_caveat':'FINN static analysis sums node cycles on longest graph path and assumes no execution overlap; board wrapper starts on command and stops at final output, excluding CPU AXI copies and preprocessing. These are related but not identical timing boundaries. Throughput is analytic and is not measured.',
'clock_caveat':b['clock_caveat'],'board_clock_mhz_configured':25,'pmu_caveat':b['pmu_caveat'],
'estimate_report_sha256':hashlib.sha256((build/'report/estimate_network_performance.json').read_bytes()).hexdigest()}
out=root/'finn_static_vs_board_cycles_20261211.json';out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
