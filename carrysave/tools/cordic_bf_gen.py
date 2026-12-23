#!/usr/bin/env python3
"""Writes dsp/cordic/cordic_bf14.yml, the Struct netlist of the 14 butterflies of models/cordic/butterfly_model.py.

    vy tools/cordic_bf_gen.py            (CarrySave root)

The texts are the templates of tools/cordic_bf_gen.yaml; the arctan constants come from the model (consts()).
Checked against the model by tools/cordic_struct_check.py."""
import sys
from pathlib import Path
from string import Template
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'models/cordic'))
import butterfly_model as bm   # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())


def buf(load):
  """Size of the smallest buffer for a load in fF (load ratio at most 4)."""
  return next(n for n in CFG['buffers'] if load <= 4 * n / 2 * CFG['inv2_fF'])


def main():
  rot, used, body, pin = bm.consts(3, True), {24}, CFG['first'], CFG['pins_fF']
  zext = lambda n, w: f'{n - w}{{Z}}, ' if n > w else ''       # unused top bits of an adder, tied low
  width = lambda j: 17 if j == 0 else 18 - j                   # bits of Z entering stage j: |Z| <= constant of stage j - 1
  for j in range(bm.NST):
    k, w, last = j + bm.K0, width(j), j == bm.NST - 1
    d = dict(j=j, jn=j + 1, k=k, nx=22 - k, ck=j // 3, rev=f'RV{j}' if j else 'REV', zsign=f'Z{j}[{w - 1}]' if j else 'S0B',
             ka=k - k // 2, kb=k // 2, bx=buf((23 - k) * pin['xor']), bs=buf((k - k // 2) * pin['cla']),
             xo='X' if last else f'X{j + 1}_', yo='Y' if last else f'Y{j + 1}_')
    for a in 'xy':                                             # the input, its shifted copy, the last bit shifted out
      net = f'{a.upper()}{j}_' if j else f'{a.upper()}0'
      d.update({a + 'a': f'{net}[21:0]' if j else f'2{{Z}}, {net}[19:0]', a + 'r': f'{net}[{k - 1}]',
                a + 'sh': f'{net}[21:{k}]' if j else f'2{{Z}}, {net}[19:{k}]'})
    body += setTmplt(CFG['stage'], d)
    if last: break
    n, wo = min(a for a in CFG['adders'] if a >= w), width(j + 1)
    used.add(n)
    one = [(rot[j] >> i) & 1 for i in reversed(range(w))]      # the constant when adding, its complement when subtracting
    zb = ', '.join(f'ZG{j}' if b else f'ZP{j}' for b in one)
    ff = wo + 1                                                # Z and REV
    d.update(rot=rot[j], n=n, zb=f'{{{zext(n, w)}{zb}}}', zw=ff - 1, ztop=wo - 1, c1=ff - ff // 2, c0=ff // 2,
             za=f'{{{zext(n, w)}Z{j}[{w - 1}:0]}}' if j else f'{{{zext(n, w)}S0B, ZP[12:0], 3{{Z}}}}',
             zs=f'{{TZ{j}[{n - w - 1}:0], DZ{j}[{w - 1}:0]}}' if n > w else f'DZ{j}[{w - 1}:0]',
             bp=buf((w - sum(one)) * pin['cla'] + pin['ci']), bg=buf(max(sum(one), 1) * pin['cla']), bc=buf((ff - ff // 2) * 2.74))
    body += setTmplt(CFG['zstage'], d)
  clas = '\n'.join(setTmplt(CFG['cla'], {'n': n}) for n in sorted(used))
  out = ROOT / CFG['out']
  out.write_text(setTmplt(CFG['head'], {'clas': clas}) + body)
  print('wrote', out)


if __name__ == '__main__':
  main()
