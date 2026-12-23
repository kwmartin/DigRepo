# Check approach 1: x*(-C) == (~x)*C + C, for C > 0, exhaustively over small widths.
import sys
sys.path.insert(0, '/home/Dropbox/programming/Python/lib')
sys.path.insert(0, '/home/Dropbox/programming/Python/CarrySave/lib')
from TwosCmpltLib import TwoCmplt

fails = n = 0
for nx in (3, 4, 6, 8):
  for nc in (3, 4, 6):
    N = nx + nc                                   # product width
    for C in range(1, 1 << (nc - 1)):             # positive coefficients
      for xi in range(-(1 << (nx - 1)), 1 << (nx - 1)):
        x = TwoCmplt(xi, nx, signed=True)
        ref = TwoCmplt(xi * -C, N, signed=True)                # true x*(-C)
        # (a) whole-word form: invert x, multiply by positive C, add constant C
        a = (~x) * TwoCmplt(C, nc, signed=True) + TwoCmplt(C, N, signed=True)
        # (b) shift-and-add form, as a fixed-coefficient CSA tree sees it:
        #     one row of sign-extended ~x << k per 1 bit of C, plus constant row C
        rows = [TwoCmplt(int(~x) << k, N, signed=True) for k in range(nc) if (C >> k) & 1]
        b = TwoCmplt(C, N, signed=True)
        for r in rows: b = b + r
        # (c) the original proposal: invert C, multiply, +1
        c = x * TwoCmplt(~C, nc, signed=True) + TwoCmplt(1, N, signed=True)
        n += 1
        if int(a) != int(ref) or int(b) != int(ref):
          fails += 1
          if fails < 5: print('FAIL', nx, nc, C, xi, int(ref), int(a), int(b))
        if (nx, nc, C, xi) == (4, 4, 3, 5):
          print(f'example x=5 C=3: ref={int(ref)} approach1={int(a)} rows={int(b)} invert-C+1={int(c)}')
print(f'{n} cases, {fails} failures (incl. x = most negative)')
