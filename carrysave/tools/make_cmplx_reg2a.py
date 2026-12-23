"""Method (A) of plan signed-cmplx-schematic-gen step 9: CMPLX_REG2A = a copy of CMPLX_REG1 (sch and sym)
edited, keeping the designer's placement. Writes km_lib/sch/CMPLX_REG2A.sch and km_lib/sym/CMPLX_REG2A.sym;
refuses if either exists. Edits, in order:
  1. MLT: KM_CMPLX_MULT3 -> KM_CMPLX_MULT4; its old pin stubs and labels removed, new ones at the new
     symbol's pins (KM_CMPLX_MULT4 has no QDK, QD, INIT, CLK; adds OVFR, OVFQ, left on labelled stubs)
  2. ports and labels: RC/QC [15:0]_[24:0] -> [15:0][23:0]; QDK port removed
  3. registers: OR[23:4] -> OR[22:3], OQ[23:4] -> OQ[22:3] (fix (a)); XRO_19,XRO[18:0] -> XRO[19:0]
  4. BUF_4 (XRO_19 -> XRO19, which drives nothing) removed; BUF[0:3] (four parallel clock buffers) -> BUFC
"""
import re
from pathlib import Path
from string import Template

setTmplt = lambda t, d: Template(t).substitute(d)
L = Path('/home/martin/.xschem/verilogParse/lib/std28_lib/km_lib')
src, dst = L / 'sch' / 'CMPLX_REG1.sch', L / 'sch' / 'CMPLX_REG2A.sch'
ssrc, sdst = L / 'sym' / 'CMPLX_REG1.sym', L / 'sym' / 'CMPLX_REG2A.sym'
assert not dst.exists() and not sdst.exists(), 'CMPLX_REG2A exists already'
MX, MY = 1040, 370                       # MLT origin in CMPLX_REG1.sch
old_mlt = lambda x, y: (1015 <= x <= 1045 and 395 <= y <= 545) or (1235 <= x <= 1265 and 415 <= y <= 485)
buf4 = lambda x, y: 1570 <= x <= 1690 and 600 <= y <= 670
STUB_L = 'N $x1 $y $x2 $y {lab=$lab}\nC {custom_devs/$sym} $x1 $y 0 0 {name=$name lab=$lab pinnumber=1}'
STUB_R = 'N $x1 $y $x2 $y {lab=$lab}\nC {custom_devs/$sym} $x2 $y 0 1 {name=$name lab=$lab pinnumber=1}'
NEW_MLT = [('L', 30, 'XR[19:0]'), ('L', 50, 'XQ[19:0]'), ('L', 70, 'RC[15:0][23:0]'), ('L', 90, 'QC[15:0][23:0]'),
           ('L', 110, 'VDD,VSS'), ('R', 30, 'OR[23:0]'), ('R', 50, 'OQ[23:0]'), ('R', 70, 'OVFR'), ('R', 90, 'OVFQ')]
RENAME = [('RC[15:0]_[24:0]', 'RC[15:0][23:0]'), ('QC[15:0]_[24:0]', 'QC[15:0][23:0]'), ('OR[23:4]', 'OR[22:3]'),
          ('OQ[23:4]', 'OQ[22:3]'), ('XRO_19,XRO[18:0]', 'XRO[19:0]')]

out, removed = [], 0
for ln in src.read_text().split('\n'):
  m = re.match(r'N (\S+) (\S+) (\S+) (\S+) \{', ln)
  c = re.match(r'C \{([^}]+)\} (\S+) (\S+) ', ln)
  if m:
    x1, y1, x2, y2 = map(float, m.groups())
    if old_mlt(x1, y1) or buf4(x1, y1) or 'lab=QDK[1:0]' in ln: removed += 1; continue
  if c:
    x, y = float(c[2]), float(c[3])
    if c[1].startswith(('devices/lab_pin', 'custom_devs/lab')) and (old_mlt(x, y) or buf4(x, y)): removed += 1; continue
    if 'lab=QDK[1:0]' in ln or 'name=BUF_4 ' in ln: removed += 1; continue
  ln = ln.replace('km_lib/sym/KM_CMPLX_MULT3.sym', 'km_lib/sym/KM_CMPLX_MULT4.sym')
  ln = ln.replace('{name=BUF[0:3] ', '{name=BUFC ')
  for a, b in RENAME:
    ln = ln.replace(f'lab={a}', f'lab={b}')
  if ln.startswith('* converted from Viewdraw'):
    ln += '\n* CMPLX_REG2A: CMPLX_REG1 edited by hand-style script (plan signed-cmplx-schematic-gen step 9, method A)'
  out.append(ln)
k = 100
for side, dy, lab in NEW_MLT:
  k += 1
  sym = 'lab_pin2.sym' if lab == 'VDD,VSS' else 'lab1_pin.sym'
  if side == 'L':
    out.insert(-1, setTmplt(STUB_L, dict(x1=MX - 20, x2=MX, y=MY + dy, lab=lab, sym=sym, name=f'g{k}')))
  else:
    out.insert(-1, setTmplt(STUB_R, dict(x1=MX + 160, x2=MX + 180, y=MY + dy, lab=lab, sym=sym, name=f'g{k}')))
dst.write_text('\n'.join(out))
print(f'{dst}: {removed} lines removed, {len(NEW_MLT)} stubs added')

# symbol: remove the QDK pin, rename RC/QC, renumber sim_pinnumber, point at the new schematic
lines, keep = ssrc.read_text().split('\n'), []
skip = 0
for i, ln in enumerate(lines):
  if 'name=QDK[1:0]' in ln:
    skip = 2; continue                    # the pin box, then its line and its text
  if skip and (ln.startswith('L ') or ln.startswith('T {QDK')):
    skip -= 1; continue
  for a, b in RENAME[:2]:
    ln = ln.replace(a, b)
  ln = ln.replace('MODEL=CMPLX_REG1', 'MODEL=CMPLX_REG2A').replace('sch/CMPLX_REG1.sch', 'sch/CMPLX_REG2A.sch')
  keep.append(ln)
n = [0]
def renum(m):
  n[0] += 1; return f'sim_pinnumber={n[0]}'
sdst.write_text(re.sub(r'sim_pinnumber=\d+', renum, '\n'.join(keep)))
print(f'{sdst}: {n[0]} pins')
