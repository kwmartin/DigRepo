"""Test of the figure editor's operations (lib/sfg_edits.py): 1500 random changes to a figure; after each one every wire must be
connected and square; what is saved must come back the same; the figure must still equal its netlist; undo must lead back to
the start.   vy tools/sfg_edit_check.py dsp/fltr/fltr5b_sfg_math.yaml [seed]
"""
import random
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'lib'))
import sfg_edits as E                    # noqa: E402
import sfg_blocks as B                   # noqa: E402
import sfg_graph as G                    # noqa: E402
from arch_netlist import Struct          # noqa: E402

arch = yaml.safe_load(Path(sys.argv[1]).read_text())
S = Struct(ROOT / arch['netlist'])


def ok(D):
    for i,b in enumerate(D.branches):
        p=D.points(i)
        for a,c in zip(p,p[1:]): assert min(abs(a[k]-c[k]) for k in (0,1))<1e-6,(b,p)
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
R = random.Random(seed)
D=E.Drawing(arch); start=D.state()
for n in range(1500):
    D.begin(); i=R.randrange(len(D.branches)); p=D.points(i); j=R.randrange(len(p)-1); names=list(D.nodes)
    op=R.choice(['line','line','node','nodes','bend','unbend','reset','align','dist','label'])
    if op=='line': D.move_line(i,j,R.randint(-6,6))
    elif op=='node': D.move_nodes([R.choice(names)],R.randint(-5,5),R.randint(-5,5))
    elif op=='nodes': D.move_nodes(R.sample(names,4),R.randint(-5,5),R.randint(-5,5))
    elif op=='bend': k=D.seg_axis(p,j); D.add_bend(i,j,round((p[j][k]+p[j+1][k])/2))
    elif op=='unbend': D.remove_bend(i,j)
    elif op=='reset': D.reset_wire(i)
    elif op=='align': D.align(R.sample(names,3),R.randint(0,1))
    elif op=='dist': D.distribute(R.sample(names,4),R.randint(0,1))
    else: D.move_label(('gain',i),[R.randint(0,99),R.randint(0,40)]) if D.branches[i].get('gain') else None
    D.commit(); ok(D)
    if n%100==0:                       # what is saved comes back the same
        a2={**arch,'edits':yaml.safe_load(E.dump(D.edits()))} if D.edits() else arch
        D2=E.Drawing(a2); assert D2.state()==D.state(),n
        strip=lambda A:[{k:b.get(k) for k in('from','to','sign','gain')} for b in A['figure']['branches']]
        assert strip(D.now)==strip(arch)
assert not B.check(D.now,S)[0] if arch.get('view')=='block' else G.check(D.now,S,periods=300,show=False)[0]==0
u=0
while D.old: D.undo(); u+=1
assert D.state()==start; print('seed',seed,'ok: 1500 random operations,',u,'changes undone to the start')
