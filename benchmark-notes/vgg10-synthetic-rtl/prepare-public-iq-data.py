from pathlib import Path
import numpy as np,pyarrow.parquet as pq,hashlib,json
r=Path(__file__).resolve().parent/'public_iq_samples';p=r/'train.parquet'
d=pq.read_table(p).to_pydict()
idx=[i for i,(a,b) in enumerate(zip(d['iq_i'],d['iq_q'])) if len(a)==len(b)==1024]
x=np.stack([np.stack([d['iq_i'][i],d['iq_q'][i]]) for i in idx]).astype(np.float32)
assert x.shape==(150,2,1024) and np.isfinite(x).all()
mods=np.array([d['modulation'][i] for i in idx]);snr=np.array([d['snr_db'][i] for i in idx])
np.savez_compressed(r/'inputs_1024.npz',x=x,modulation=mods,snr=snr,source_row=np.array(idx))
info={'source':'https://huggingface.co/datasets/alirezaaminzadeh/radioml-2018-samples','revision':'555e3e1','license_as_listed':'mit','provenance':'dataset card does not establish original RadioML2018 lineage; exploratory IQ-like samples only','sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'rows_total':550,'rows_1024_used':len(x),'rows_1020_excluded':400,'modulations_in_1024':sorted(set(mods.tolist())),'snrs':sorted(set(snr.tolist()))}
(r/'manifest_recreated.json').write_text(json.dumps(info,indent=2)+'\n');print(json.dumps(info))
