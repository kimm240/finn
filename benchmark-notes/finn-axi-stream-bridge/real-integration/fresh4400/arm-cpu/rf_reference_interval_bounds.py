from pathlib import Path
import hashlib, json, re
r=Path(__file__).resolve().parent.parent
source=r/'scalehls_integer8_full_probe_20261210/weights.h'
text=source.read_text()
arrays={}
for ty,name,size,values in re.findall(r'static const (int8_t|int32_t) (\w+)\[(\d+)\] = \{([^}]*)\};',text):
    a=[int(x) for x in re.findall(r'-?\d+',values)]
    assert len(a)==int(size),name
    arrays[name]=a
def interval(weights,lo,hi,bias=0):
    lower=upper=bias
    for w in weights:
        candidates=(0,lo*w,hi*w)
        lower+=min(candidates);upper+=max(candidates)
    return lower,upper
def bits(lo,hi):
    for width in range(1,129):
        if -(1<<(width-1))<=lo and hi<(1<<(width-1)):return width
    raise ValueError('range too large')
layers={}
for name,channels,lo,hi in [('head_w',2,-128,127),('res1_c1_w',8,0,255),
                             ('res1_c2_w',8,0,255),('res2_c1_w',8,0,255),
                             ('res2_c2_w',8,0,255)]:
    a=arrays[name]; bounds=[interval(a[o*channels*3:(o+1)*channels*3],lo,hi) for o in range(8)]
    lower=min(x[0] for x in bounds);upper=max(x[1] for x in bounds)
    layers[name]={'input_interval':[lo,hi],'sum_interval':[lower,upper],'signed_bits':bits(lower,upper)}
weights=arrays['fc_weight'];bias=arrays['fc_bias']
bounds=[interval(weights[o::11],0,255,bias[o]) for o in range(11)]
lower=min(x[0] for x in bounds);upper=max(x[1] for x in bounds)
layers['fc_weight']={'input_interval':[0,255],'sum_interval':[lower,upper],'signed_bits':bits(lower,upper)}
result={'scope':'Conservative value intervals for the hand-written integer RF reference, any signed 8-bit input. Not a proof of hls4ml graph equivalence or a synthesis result.',
        'assumptions':['weights and execution structure match rf_integer8.cpp',
                       'threshold() returns low+offset with 0 <= low <= 255; offset is 0 or -128',
                       'each variable is bounded independently; zero is included for convolution padding',
                       'the dense input follows the second residual threshold and is in 0..255',
                       'signed interval bounds cover all partial sums as each product interval includes zero'],
        'weights_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'layers':layers}
out=Path(__file__).resolve().parent/'rf_reference_interval_bounds.json'
out.write_text(json.dumps(result,indent=2)+chr(10))
print(json.dumps(result,indent=2))
