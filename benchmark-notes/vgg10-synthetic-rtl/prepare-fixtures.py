from pathlib import Path
import json,time
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
root=Path(__file__).resolve().parent
out=root/'real_robustness_synthetic_20261211'
out.mkdir(exist_ok=False)
m=ModelWrapper(str(root/'preprocessed.onnx'))
shape=tuple(m.get_tensor_shape(m.graph.input[0].name));assert shape==(1,2,1024,1)
rng=np.random.default_rng(20261211)
candidates=[('zeros',np.zeros(shape,dtype=np.float32)),('positive_extreme',np.full(shape,7,dtype=np.float32)),
 ('negative_extreme',np.full(shape,-8,dtype=np.float32)),('alternating',np.tile(np.array([-8,7],dtype=np.float32),1024).reshape(shape)),
 ('random_seed_20261211',rng.integers(-8,8,size=shape).astype(np.float32))]
res=[];t=time.monotonic()
for name,x in candidates:
 y=execute_onnx(m,{m.graph.input[0].name:x})[m.graph.output[0].name]
 assert y.shape==(1,1)
 res.append((name,x,y))
 print('CANDIDATE',name,'class',y.tolist(),flush=True)
selected=[res[0],res[3],res[4]]
np.save(out/'inputs.npy',np.concatenate([x[1] for x in selected],axis=0))
np.save(out/'expected.npy',np.concatenate([x[2] for x in selected],axis=0))
(out/'fixture.json').write_text(json.dumps({'scope':'three synthetic INT8 inputs restricted to -8 through 7 for full VGG10 stitched RTL; not real RF accuracy','cases':[{'name':x[0],'class':int(x[2].item())} for x in selected],'reference_wall_seconds':time.monotonic()-t},indent=2)+'\n')
