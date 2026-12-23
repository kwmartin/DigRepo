`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_DIFF2SNGL (INP,INN,PD,IBIAS,OUT,VDD,VSS);
  input INP,INN,PD,IBIAS,VDD,VSS;
output OUT;

  assign #(`DIFF2SNGL * `DLY_MLTPLY) OUT = ~PD & INP;

endmodule
