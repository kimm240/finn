# Signed-input candidate passes first synthesized-model sample

The corrected isolated RTL passed behavioral XSim on 5 samples and 55 outputs. The xc7z020 OOC synthesis stage plus behavioral check took 96.254 seconds. The short post-synthesis trace matched the original behavioral state/accumulator over 35 observed cycles. The complete post-synthesis functional XSim test then passed 1 sample and 11 reference outputs with 198,658 wrapper cycles; the timed stage took 168.004 seconds.

This supports the diagnosis that the original input sign extension was not preserved in synthesis, but one input is not proof for all inputs and the modified RTL is not yet validated on hardware. A fresh isolated whole-system block design passed in 22.287 seconds. Guarded whole-system synthesis and implementation began 2026-12-10 06:29:15 UTC, with 220-sample hardware comparison waiting behind timing checks. The earlier incorrect hardware run remains recorded separately.

Subsequently, the whole system completed and 220 actual-board inputs matched all 2,420 reference logits; see board/README.md for measurements and limitations.
