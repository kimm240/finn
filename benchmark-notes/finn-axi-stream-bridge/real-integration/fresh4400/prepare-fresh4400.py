from pathlib import Path
import json,subprocess,time,numpy as np,hashlib
r=Path('/home/user/ai-toolchain-benchmark-20261208/rf');out=r/'zynq7_finn_fresh4400_20261211'
out.mkdir(exist_ok=False);q=np.loadtxt(r/'fresh4400_finn_integer_inputs.txt',dtype=np.int16)
assert q.shape==(4400,256) and q.min()>=-128 and q.max()<=127
native=r/'direct_integer8_finn_matched_20261210/native_batch'
start=time.monotonic()
with (r/'fresh4400_finn_integer_inputs.txt').open() as f:proc=subprocess.run([str(native)],stdin=f,stdout=subprocess.PIPE,check=True)
pred=np.fromstring(proc.stdout.decode(),sep=' ',dtype=np.int64).reshape(-1,11)
assert pred.shape==(4400,11)
old=np.loadtxt(r/'direct_integer8_finn_matched_20261210/native_220_outputs.txt',dtype=np.int64)
with (r/'direct_integer8_finn_matched_20261210/native_220_inputs.txt').open() as f:check=subprocess.run([str(native)],stdin=f,stdout=subprocess.PIPE,check=True)
assert np.array_equal(np.fromstring(check.stdout.decode(),sep=' ',dtype=np.int64).reshape(-1,11),old)
fixture=np.concatenate([q,pred],axis=1)
np.savetxt(out/'fixtures.txt',fixture,fmt='%d')
d=np.load(r/'legacy13_fresh4400.npz');truth=d['y'];fp=d['fp32']
rpt={'samples':4400,'scope':'prepare proxy expected outputs and inputs for actual FINN Zynq board; not board results',
'proxy_correct':int(np.sum(pred.argmax(1)==truth)),'fp32_correct':int(np.sum(fp.argmax(1)==truth)),'proxy_fp32_agree':int(np.sum(pred.argmax(1)==fp.argmax(1))),
'prior220_exact':True,'fixture_sha256':hashlib.sha256((out/'fixtures.txt').read_bytes()).hexdigest(),'wall_seconds':time.monotonic()-start}
(out/'fixture_info.json').write_text(json.dumps(rpt,indent=2)+'\n');print(json.dumps(rpt))
