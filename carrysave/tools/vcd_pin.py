"""Print the changes of chosen wires inside one period of an iVerilog VCD (2026-12-01; docs/procedures/flow.md 3.7). usage: VCD CLKPATH PERIOD PATH..."""
import sys
vcd, clk, n, want = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4:]
stack, ids, scale = [], {}, 1.0
f = open(vcd)
for line in f:
    t = line.split()
    if not t: continue
    if t[0] == '$timescale':
        ts = t[1] if len(t) > 1 and t[1] != '$end' else next(f).split()[0]
        scale = {'1fs': 1e-3, '1ps': 1.0}[ts]
    elif t[0] == '$scope': stack.append(t[2])
    elif t[0] == '$upscope': stack.pop()
    elif t[0] == '$var':
        p = '.'.join(stack + [t[4]])
        if p in want or p == clk: ids.setdefault(t[3], []).append(p)
    elif t[0] == '$enddefinitions': break
now, ch, edges, cv = 0, {}, [], None
for line in f:
    if line[0] == '#': now = int(line[1:]) * scale; continue
    k = line[1:].strip()
    if line[0] in '01xz' and k in ids:
        for p in ids[k]:
            if p == clk:
                if cv == '1' and line[0] == '0': edges.append(now)
                cv = line[0]
            else: ch.setdefault(p, []).append((now, line[0]))
e0, e1 = edges[n], edges[n + 1]
print(f'period {n}: falling edges at {e0} and {e1} ps')
for p in want:
    print(f'  {p.split(".", 2)[-1]}:', [(round(t - e0, 1), v) for t, v in ch.get(p, []) if e0 - 50 <= t < e1 + 50])
