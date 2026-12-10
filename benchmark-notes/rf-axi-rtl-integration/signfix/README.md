# Experimental RF signed-input fix

This isolated candidate stores input bytes in signed 8-bit memory and explicitly sign-extends them when read. The original design exhibited a first-convolution behavioral/post-synthesis accumulator difference consistent with zero-extension of negative bytes; this is still a hypothesis. Behavioral XSim passed 5 samples / 55 outputs. OOC synthesis for xc7z020 and a first-sample post-synthesis functional check passed. The whole-system build is running; no board correctness is claimed yet.

The source file is the candidate; prepare_signfix.py creates its isolated workspace from the prior validated files, while signfix_run.sh runs behavioral simulation and OOC synthesis. signfix_post_synth.sh tests the exported synthesized netlist and watch_signfix.py starts it only after timed synthesis succeeds. Runtime timing records and all failed attempts remain separate; elapsed time here is work by an existing agent, not independent fresh-agent model development.
