import json,time,traceback,shutil
from pathlib import Path
from qonnx.core.modelwrapper import ModelWrapper
from finn.builder.build_dataflow_config import DataflowBuildConfig,DataflowOutputType,VerificationStepType
from finn.builder.build_dataflow_steps import verify_step,prepare_for_stitched_ip_rtlsim
root=Path(__file__).resolve().parent; fixture=root/'real_robustness_synthetic_20261211';out=root/'finn_4d_synthetic3_rtlsim_20261211'
out.mkdir(exist_ok=False);(out/"intermediate_models").mkdir();shutil.copy2(root/"finn_4d_rtlsim/intermediate_models/dataflow_parent.onnx",out/"intermediate_models/dataflow_parent.onnx");t=time.monotonic()
d={'status':'started','scope':'three synthetic INT8 inputs restricted to -8 through 7, VGG10 output class only, ZCU104 target; not real RF accuracy'}
try:
 m=ModelWrapper(str(root/'finn_4d_rtlsim/intermediate_models/step_create_stitched_ip.onnx'))
 cfg=DataflowBuildConfig(output_dir=str(out),fpga_part='xczu7ev-ffvc1156-2-e',synth_clk_period_ns=10,generate_outputs=[DataflowOutputType.STITCHED_IP],verify_steps=[VerificationStepType.STITCHED_IP_RTLSIM],verify_input_npy=str(fixture/'inputs.npy'),verify_expected_output_npy=str(fixture/'expected.npy'),save_intermediate_models=True,verify_batch_size=3,enable_build_pdb_debug=False)
 m=prepare_for_stitched_ip_rtlsim(m,cfg)
 verify_step(m,cfg,'stitched_synthetic3_class',need_parent=True,batched=True)
 files=list((out/'verification_output').glob('verify_stitched_synthetic3_class_*'))
 d['artifacts']=[str(x) for x in files]
 if len(files)!=1:raise ValueError('expected one verification artifact, got '+str(len(files)))
 d['status']='pass' if '_SUCCESS.' in files[0].name else 'fail'
except Exception as e:d.update(status='failed',error=str(e),traceback=traceback.format_exc())
d['elapsed_seconds']=time.monotonic()-t
(out/'result.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(d,indent=2),flush=True)
if d['status']!='pass':raise SystemExit(1)
