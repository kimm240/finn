# ONNX element type restriction

ONNX ReduceMean permits integer and bfloat16 tensors, while GlobalAveragePool accepts float16, float32 and float64. The original new conversion pass did not check this and could produce an invalid ONNX graph for unsupported types. The pass now transforms only inputs with one of the pool operator's supported element types and leaves missing/undefined type information and other types unchanged.

Six added negative cases (int32, int64, uint32, uint64, bfloat16 and undefined) all failed before the fix. All 23 focused cases pass after the fix, including positive float16/float32/float64 cases, spatial axis variants and Streamline integration. The earlier two ResNet-50 graphs have ONNX FLOAT (1) ReduceMean inputs; both still rewrite using the guarded pass. Existing mixed-W4/W6 pipeline experiments were started with the previous pass and FLOAT inputs, so the type guard does not change whether those particular nodes qualify; this does not replace a fresh full FPGA verification.

No PR. Results concern ONNX graph validity and focused conversion behavior, not numerical equivalence for every input.
