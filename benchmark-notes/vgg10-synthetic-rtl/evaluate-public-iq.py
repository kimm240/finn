from pathlib import Path
import numpy as np,json,time,hashlib
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
p=Path(__file__).resolve().parent;d=np.load(p/'public_iq_samples/inputs_1024.npz');m=ModelWrapper(str(p/'preprocessed.onnx'))
assert str(m.get_tensor_datatype(m.graph.input[0].name))=='INT8'
sel=[]
for name in sorted(set(d['modulation'])):
 for snr in (10,20,30):
  idx=np.flatnonzero((d['modulation']==name)&(d['snr']==snr))[:3]
  assert len(idx)==3,(name,snr,len(idx))
  sel.extend(idx.tolist())
assert len(sel)==27
r=[];t=time.monotonic()
for i in sel:
 raw=d['x'][i]
 x=np.clip(np.rint(raw*64),-128,127).astype(np.float32)[None,:,:,None]
 ctx=execute_onnx(m,{m.graph.input[0].name:x},return_full_exec_context=True)
 logits=ctx['Mul_20_out0'].reshape(-1);y=int(ctx[m.graph.output[0].name].item())
 assert y==int(np.argmax(logits))
 r.append({'index':int(i),'source_row':int(d['source_row'][i]),'modulation':str(d['modulation'][i]),'snr':int(d['snr'][i]),'pred_class':y,'range_clipped_fraction':float(np.mean((raw < -2)|(raw>127/64))),'logit_max':float(logits.max())})
counts={}
for a in r:counts[str(a['pred_class'])]=counts.get(str(a['pred_class']),0)+1
o={'scope':'27 exploratory external IQ-like samples; unknown dataset provenance and preprocessing; QONNX CPU only','input_dtype':'INT8','input_dequant_scale':0.015625,'preprocessing':'provisional round(raw*64) clipped to [-128,127]','samples':r,'predicted_class_counts':counts,'wall_seconds':time.monotonic()-t}
(p/'public_iq_samples/qonnx_27_int8_results.json').write_text(json.dumps(o,indent=2)+'\n')
print('PUBLIC_IQ_CLASSES',counts,flush=True)
