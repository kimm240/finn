from pathlib import Path
import json,csv
r=Path('/home/user/ai-toolchain-benchmark-20261208/rf')
b=json.loads((r/'zynq7_finn_fresh4400_20261211/board_metrics_4400.json').read_text())
q=json.loads((r/'zynq7_finn_fresh4400_20261211/qonnx_all4400_result.json').read_text())
a=json.loads((r/'vitis_ai/fresh4400_default_20261211.json').read_text())
c=json.loads((r/'vitis_ai/fresh4400_maxrange_20261211.json').read_text())
assert b['state']=='completed' and q['state']=='completed' and q['matched_outputs']==b['matched_integer_outputs_against_native_proxy']==48400
assert b['samples']==a['samples']==c['samples']==4400 and b['fp32_correct']==a['fp32_correct']==c['fp32_correct']
assert len(b['per_snr'])==len(a['per_snr'])==len(c['per_snr'])==20
am={x['snr_db']:x for x in a['per_snr']};cm={x['snr_db']:x for x in c['per_snr']}
rows=[]
for row in b['per_snr']:
 snr=row['snr_db'];z=am[snr];w=cm[snr]
 assert row['n']==z['samples']==w['samples']==220
 assert row['fp32_correct']==z['fp32_correct']==w['fp32_correct']
 rows.append({'snr_db':snr,'samples':220,'fp32_correct':row['fp32_correct'],'finn_board_correct':row['board_correct'],'vai_default_host_correct':z['quant_correct'],'vai_maxrange_host_correct':w['quant_correct'],
 'finn_board_agrees_fp32':row['fp32_agree'],'vai_default_agrees_fp32':z['agreement'],'vai_maxrange_agrees_fp32':w['agreement']})
assert sum(x['finn_board_correct'] for x in rows)==b['board_correct']
assert sum(x['vai_default_host_correct'] for x in rows)==a['quant_correct']
assert sum(x['vai_maxrange_host_correct'] for x in rows)==c['quant_correct']
info={'scope':'same 4400 RadioML2016a held-out frames, same original FP32 weights, FINN actual board versus Vitis AI 1.3 CPU fake quant; NOT matched deployed FPGA paths','caveats':['Vitis AI model uses mathematically equivalent Conv2D representation and different quantization; QONNX/FINN uses its own integer scheme.','Vitis AI outcomes are host quantizer simulation; compiled DPU model not executed and CPU pooling partition remains.','Frame selection is outside original train/validation subset but drawn from same corpus; not independently acquired.','Max-range tuning used separate 220 calibration signals and a previously inspected 220-frame exploratory set; fresh 4400 did not guide the selection.','Clocks, PMU, and timing scope do not affect these classification counts; no hardware VAI latency/resources inferred.'],
'fp32_correct':b['fp32_correct'],'finn_board_correct':b['board_correct'],'vai_default_host_correct':a['quant_correct'],'vai_maxrange_host_correct':c['quant_correct'],
'fp32_agreement':{'finn_board':b['board_fp32_agree'],'vai_default_host':a['agreement'],'vai_maxrange_host':c['agreement']},'per_snr':rows}
(r/'finn_board_vai_host_same4400_20261211.json').write_text(json.dumps(info,indent=2)+'\n')
with (r/'finn_board_vai_host_same4400_20261211.csv').open('w',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
print(json.dumps({k:v for k,v in info.items() if k!='per_snr'},indent=2))
