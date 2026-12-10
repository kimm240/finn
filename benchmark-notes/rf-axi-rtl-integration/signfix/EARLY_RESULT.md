# Signed-input candidate: initial post-synthesis check

The isolated candidate passed 5-sample / 55-output behavioral XSim and xc7z020 out-of-context synthesis. The combined behavioral-and-synthesis stage took 96.254 seconds wall time on a shared host. A short post-synthesis XSim trace matched the original behavioral RTL for all first 35 observed state/accumulator cycles, including the previously divergent first convolution accumulator (-2037). The short diagnostic stage took 16.626 seconds.

This supports the input-sign-extension hypothesis only for the observed early cycles. The first complete post-synthesis output is still being checked; no board retest or complete functional repair is claimed yet. The timer measures tool stages, not fresh-agent development time.
