"""Graph-only fork/rejoin inventory; does not model HLS cycles or prove deadlock."""
from pathlib import Path
from collections import Counter,defaultdict,deque
import json,hashlib,datetime
import onnx
root=Path("/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn")
path=root/"realcal_full_stitch_attempt_20261212/stitched_model.onnx"
m=onnx.load(path)
nodes=list(m.graph.node)
cons=defaultdict(list)
for i,n in enumerate(nodes):
 for x in n.input:cons[x].append(i)
def bfs(start):
 # Track the shortest path by operator count to each reachable node.
 q=deque([(start,[])])
 seen={}
 while q:
  tensor,path0=q.popleft()
  for j in cons[tensor]:
   if j in seen:continue
   path1=path0+[j];seen[j]=path1
   for z in nodes[j].output:q.append((z,path1))
 return seen
def summary(path):
 types=Counter(nodes[i].op_type for i in path)
 fifos=[]
 for i in path:
  n=nodes[i]
  if n.op_type.startswith("StreamingFIFO"):
   attrs={a.name:onnx.helper.get_attribute_value(a) for a in n.attribute}
   fifos.append({"name":n.name,"depth":int(attrs.get("depth",0))})
 return {"nodes":len(path),"operator_counts":dict(types),"fifos":fifos}
forks=[]
for i,n in enumerate(nodes):
 if not n.op_type.startswith("DuplicateStreams") or len(n.output)!=2:continue
 a,b=(bfs(x) for x in n.output)
 common=set(a)&set(b)
 merge=min(common,key=lambda j:(max(len(a[j]),len(b[j])),len(a[j])+len(b[j]),j)) if common else None
 item={"fork":n.name,"outputs":list(n.output),"nearest_common_descendant":None}
 if merge is not None:
  item["nearest_common_descendant"]={"name":nodes[merge].name,"op_type":nodes[merge].op_type,"input_count":len(nodes[merge].input),"branch_0":summary(a[merge][:-1]),"branch_1":summary(b[merge][:-1])}
 forks.append(item)
depths=Counter()
for n in nodes:
 if n.op_type.startswith("StreamingFIFO"):
  attrs={a.name:onnx.helper.get_attribute_value(a) for a in n.attribute};depths[str(attrs.get("depth","missing"))]+=1
r={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"graph_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"node_count":len(nodes),"operator_counts":dict(Counter(n.op_type for n in nodes)),"fifo_depths":dict(depths),"forks":forks,"limits":["Nearest common graph descendant by node count, not necessarily a validated hardware join or complete path analysis","Node depth alone cannot establish deadlock, FIFO sizing, cycle latency, or which path is stalled","Does not inspect FIFO occupancy or RTL handshake signals","No change to or restart of the running simulator"]}
Path(__file__).with_name("result.json").write_text(json.dumps(r,indent=2)+"\n")
print(json.dumps({"fifo_depths":r["fifo_depths"],"forks":len(forks),"joins":Counter(x["nearest_common_descendant"]["op_type"] if x["nearest_common_descendant"] else "none" for x in forks)},indent=2))
