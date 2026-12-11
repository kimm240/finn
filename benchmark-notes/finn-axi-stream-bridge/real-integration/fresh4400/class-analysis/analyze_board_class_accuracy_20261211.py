from pathlib import Path
import csv,hashlib,json,struct
import numpy as np
r=Path("/home/user/ai-toolchain-benchmark-20261208/rf");p=r/"zynq7_finn_fresh4400_20261211"
state=json.loads((p/"board_run.json").read_text());assert state["state"]=="completed" and state["samples_completed"]==4400 and state["matched_outputs"]==48400
frames=[];offset=0;hashes=[]
for b in state["batches"]:
 assert b["offset"]==offset
 f=p/("batch_%04d_%03d.output.bin"%(offset,b["count"]));raw=f.read_bytes();assert len(raw)==b["count"]*60
 frames.extend(struct.iter_unpack("<15i",raw));hashes.append({"file":f.name,"sha256":hashlib.sha256(raw).hexdigest()});offset+=b["count"]
a=np.asarray(frames,dtype=np.int64);assert a.shape==(4400,15)
d=np.load(r/"legacy13_fresh4400.npz");truth=d["y"];fp=d["fp32"].argmax(1);pred=a[:,:11].argmax(1);classes=json.loads((r/"training.json").read_text())["classes"];assert len(classes)==11
prior=json.loads((p/"board_metrics_4400.json").read_text());assert (pred==truth).sum()==prior["board_correct"]==1260 and (fp==truth).sum()==prior["fp32_correct"]==1304 and (pred==fp).sum()==prior["board_fp32_agree"]
rows=[]
for i,name in enumerate(classes):
 mask=truth==i;n=int(mask.sum());assert n==400
 rows.append({"class":name,"samples":n,"fp32_correct":int((fp[mask]==i).sum()),"board_correct":int((pred[mask]==i).sum()),"fp32_board_agree":int((fp[mask]==pred[mask]).sum()),"board_only_correct":int(((pred[mask]==i)&(fp[mask]!=i)).sum()),"fp32_only_correct":int(((fp[mask]==i)&(pred[mask]!=i)).sum())})
conf=np.zeros((11,11),dtype=int);np.add.at(conf,(truth,pred),1)
out={"state":"completed","scope":"physical FINN RF output versus FP32 ONNX on 4400 fresh frames from RadioML2016.10a, same original weights with different quantization; same corpus as training, not independently collected", "samples":4400,"rows":rows,"confusion_matrix_order":classes,"board_confusion_matrix":conf.tolist(),"board_batch_sha256":hashes,"fixture_sha256":hashlib.sha256((r/"legacy13_fresh4400.npz").read_bytes()).hexdigest(),"limitations":["FINN accuracy represents same integer outputs as direct HLS and RTL verified on these frames; Vitis AI and hls4ml FPGA execution are not represented here", "4400 board outputs already acquired; no new hardware inference or latency measurement", "per-class counts are descriptive, not independent deployment accuracy"]}
(r/"board_4400_per_class_20261211.json").write_text(json.dumps(out,indent=2)+"\n")
with (r/"board_4400_per_class_20261211.csv").open("w",newline="") as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
print(json.dumps({"rows":rows,"samples":4400},indent=2))
