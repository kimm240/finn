#!/usr/bin/env python3
"""Resolve this probe's FIXED_INPUT conditionals without tool-specific -define."""
import sys
from pathlib import Path
source=Path('probe.sv').read_text().splitlines(keepends=True)
fixed=sys.argv[1]=='fixed'
out=[]; active=True; inside=False
for line in source:
    directive=line.strip()
    if directive=='`ifdef FIXED_INPUT':
        if inside: raise SystemExit('nested conditional is not supported')
        inside=True; active=fixed
    elif directive=='`else' and inside: active=not fixed
    elif directive=='`endif' and inside: inside=False; active=True
    elif active: out.append(line)
if inside: raise SystemExit('unclosed conditional')
Path(sys.argv[2]).write_text(''.join(out))
