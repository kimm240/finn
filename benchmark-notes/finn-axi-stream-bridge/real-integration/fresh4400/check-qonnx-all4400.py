from pathlib import Path
import json,time,os,traceback,numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
r=Path('/home/user/ai-toolchain-benchmark-20261208/rf');p=Path(__file__).resolve().parent;out=p/'qonnx_all4400_result.json'
assert not out.exists()
model=ModelWrapper(str(r/'finn/rf_integer8_full.onnx'))
fixture=np.loadtxt(p/'fixtures.txt',dtype=np.int64);assert fixture.shape==(4400,267)
result={'state':'running','scope':'all 4400 fresh inputs, QONNX software vs native integer proxy; no new RTL simulation','samples_total':4400,'samples_checked':0,'matched_outputs':0,'mismatches':[]}
def save():
 tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps(result,indent=2)+'\n');os.replace(tmp,out)
save();t=time.monotonic()
try:
 for i,row in enumerate(fixture):
  x=row[:256].astype(np.float32).reshape(1,2,1,128)
  y=execute_onnx(model,{model.graph.input[0].name:x})[model.graph.output[0].name].reshape(-1)
  assert y.shape==(11,)
  got=row[256:];bad=np.flatnonzero(y!=got)
  if len(bad):
   result['mismatches'].append({'index':i,'positions':bad.tolist(),'qonnx':y[bad].tolist(),'native':got[bad].tolist()})
   raise ValueError('QONNX mismatch at input '+str(i))
  result['samples_checked']=i+1;result['matched_outputs']+=(11-len(bad))
  if (i+1)%50==0:result['elapsed_seconds']=time.monotonic()-t;save()
 result['state']='completed'
except Exception as e:
 result.update(state='failed',error=repr(e),traceback=traceback.format_exc())
finally:
 result['elapsed_seconds']=time.monotonic()-t;save()
print(json.dumps(result,indent=2),flush=True)
if result['state']!='completed':raise SystemExit(1)
