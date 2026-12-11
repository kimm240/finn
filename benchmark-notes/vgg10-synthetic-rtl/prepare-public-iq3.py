from pathlib import Path
import json,numpy as np
root=Path(__file__).resolve().parent;p=root/'public_iq_samples'
r=json.loads((p/'qonnx_27_int8_results.json').read_text());d=np.load(p/'inputs_1024.npz')
selected=[next(a for a in r['samples'] if a['pred_class']==k) for k in (20,22,10)]
x=np.stack([np.clip(np.rint(d['x'][a['index']]*64),-128,127)[:,:,None] for a in selected]).astype(np.float32)
y=np.array([[a['pred_class']] for a in selected],dtype=np.float32)
assert x.shape==(3,2,1024,1) and y.shape==(3,1)
out=root/'public_iq_3class_fixture_20261211';out.mkdir(exist_ok=True)
np.save(out/'inputs.npy',x);np.save(out/'expected.npy',y)
(out/'fixture.json').write_text(json.dumps({'samples':selected,'scope':'public IQ-like signals, uncertain provenance; provisional scaling'},indent=2)+'\n')
print('expected classes',y.flatten().tolist())
