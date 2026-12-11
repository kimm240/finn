from pathlib import Path
import numpy as np,json,time
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
r=Path(__file__).resolve().parent;m=ModelWrapper(str(r/'preprocessed.onnx'));rng=np.random.default_rng(2718); counts={}; examples={};t=time.monotonic()
for i in range(32):
 x=rng.integers(-8,8,size=(1,2,1024,1)).astype(np.float32)
 y=execute_onnx(m,{m.graph.input[0].name:x})[m.graph.output[0].name]
 k=int(y.item());counts[k]=counts.get(k,0)+1
 if k not in examples:examples[k]=(i,x,y)
print('SCAN',counts,flush=True)
out=r/'real_robustness_synthetic_20261211'
for k,(i,x,y) in examples.items():
 np.save(out/('class_'+str(k)+'_input.npy'),x);np.save(out/('class_'+str(k)+'_expected.npy'),y)
(out/'scan.json').write_text(json.dumps({'sample_count':32,'counts':counts,'representative_seeds':{k:i for k,(i,_,__) in examples.items()},'elapsed_seconds':time.monotonic()-t},indent=2)+'\n')
