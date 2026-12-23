import sys
import os
from math import *
import numpy as np

SIN_MAX = 2047.0

idlSin = []
rom0Vals = []
rom1Vals = []
rm0Vals = []
rm1Vals = []

def idlSn(i :int, j :int, k :int) -> float:
  indx = (i<<8) + (j<<4) + k
  arg = (pi/2)*indx/4096.0
  sn = sin(arg)*SIN_MAX
  return(sn)

def main():
  for i in range(4096):
    arg = (pi/2.0) * i / 4096.0
    idlSin.append(sin(arg) * SIN_MAX)

  for i in range(256):
    # rom0Vals.append(int(idlSin[i<<4] - (i<<3)))
    rom0Vals.append(round(idlSin[i<<4]))
    rm0Vals.append(round(idlSin[i<<4]) - (i<<3))
  aa = 0

#    indx1 = int((i & 0xFF0) /16)
#    indx2 = (i & 0xF00) /16 + (i & 0XF)
#    indx3 = indx1 + indx2

  for i in range(16):
    for k in range(16):
      rom1Vals.append(0.0)
      rm1Vals.append(0.0)
    errs = []
    for j in range(16):
      indx1 = (i<<8) + (j<<4)
      sn = idlSin[indx1]
      indx2 = (i<<4) + j
      rm0Val = rom0Vals[indx2]
      for k in range(16):
        indx3 = (i<<4) + k
        indx4 = (indx2<<4) + k
        rom1Vals[indx3] = rom1Vals[indx3] + (idlSin[indx4] - rm0Val)/16.0
        rm1Vals[indx3] = rom1Vals[indx3] - k
      aa = 0
    aa = 0

  aa = 0
  for i in range(256):
    rom1Vals[i] = round(rom1Vals[i])
    rm1Vals[i] = round(rm1Vals[i])
  aa = 0

  sinApprx = []
  sinErr = []
  sin2Err = []
  pos_err = 0.0
  neg_err = 0.0
  for i in range(4096):
    indx1 = (i & 0xFF0)>>4
    indx2 = ((i & 0xF00)>>4) + (i & 0XF)

    sin2 = rom0Vals[indx1] + rom1Vals[indx2]
    sin3 = (rm0Vals[indx1] + (indx1<<3)) + (rm1Vals[indx2] + (indx2&0XF))
    err = sin2 - idlSin[i]
    err2 = sin3 - idlSin[i]
    pos_err = err if err > pos_err else pos_err
    if (err < neg_err): neg_err = err

    sinApprx.append(sin2)
    sinErr.append(err)
    sin2Err.append(err2)
  iS = idlSn(0xf,0xf,0xf)
  aa=0

if __name__ == '__main__':
  main()
  a = 1
