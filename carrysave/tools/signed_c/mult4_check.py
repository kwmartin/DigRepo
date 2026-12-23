"""KM_CS_MULT4 and its 28-bit rows against Python (designer, 2026-12-03; docs/designs/ldi_resonator.md "LDI_RSNTR4's datapath").

  vy tools/signed_c/mult4_check.py [N]        (CarrySave root; N random vectors per check, default 2000)

1. Struct of SimLib dsp/km_signed/csa28_a3.yml (its gates, not the model): SUM + CRY = A + B + C (mod 2^28).
2. Struct of csa28_a2s1e.yml: SUM + CRY = A + B - ENBL*C (mod 2^28).
3. Struct of km_cs_mult4.yml (KM_COEFF_MUX4 by its gates, the CSA28 rows by their models): S + C (mod 2^28) =
   models/ldi_resonator/ldi_rsntr4_model.py mult24(table(K), SIG, 4) mod 2^28; K random with 0 < K < 2^19, 15K < 2^23
   (the loop coefficient K4 = round(k 2^20), k < 0.5) and also C-like K near 2^19 (XQ's c), SIG random 24-bit.
"""
import random, sys
from pathlib import Path
sys.path.insert(0, 'lib'); sys.path.insert(0, 'tools'); sys.path.insert(0, 'models/ldi_resonator')
from arch_netlist import Struct
import ldi_rsntr4_model as V

SIM = Path('/home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/km_signed')
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
M28 = (1 << 28) - 1
random.seed(11)
r = lambda b: random.randrange(1 << b)

# step_many: every vector in one call (one Swift run with CARRYSAVE_SWIFT=1, docs/procedures/swift_sim.md)
s = Struct(SIM / 'csa28_a3.yml'); bad = 0
vec = [(r(28), r(28), r(28)) for _ in range(N)]
for (a, b, c), o in zip(vec, s.step_many([{'A': a, 'B': b, 'C': c} for a, b, c in vec])):
  bad += ((o['SUM'] + o['CRY']) & M28) != ((a + b + c) & M28)
print(f'CSA28_A3    {N} vectors: {bad} differences')

s = Struct(SIM / 'csa28_a2s1e.yml'); bad = 0
vec = [(r(28), r(28), r(28), r(1)) for _ in range(N)]
for (a, b, c, e), o in zip(vec, s.step_many([{'A': a, 'B': b, 'C': c, 'ENBL': e} for a, b, c, e in vec])):
  bad += ((o['SUM'] + o['CRY']) & M28) != ((a + b - e * c) & M28)
print(f'CSA28_A2S1E {N} vectors: {bad} differences')

s = Struct(SIM / 'km_cs_mult4.yml'); bad = 0
vec = []
for i in range(N):
  K = random.randrange(1, (1 << 23) // 15) if i % 2 else random.randrange(500000, 1 << 19)
  e = V.table(K)
  vec.append((e, sum((x & 0xFFFFFF) << (24 * j) for j, x in enumerate(e)), random.randrange(-(1 << 23), 1 << 23)))
for (e, D, x), o in zip(vec, s.step_many([{'SIG': x & 0xFFFFFF, 'D': D} for _, D, x in vec])):
  bad += ((o['S'] + o['C']) & M28) != (V.mult24(e, x, 4) & M28)
print(f'KM_CS_MULT4 {N} vectors: {bad} differences against mult24(g = 4)')
