`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_PRPLGC (D1P,D1N,D2P,D2N,OVWR,OVAL,OUTP,OUTN,VDD,VSS);
  input D1P,D1N,D2P,D2N,OVWR,OVAL,VDD,VSS;
  output OUTP,OUTN;

  assign #(`PRPLGC * `DLY_MLTPLY) OUTP = OVWR ? OVAL : (D1P | D2P);
  assign #(`PRPLGC * `DLY_MLTPLY) OUTN = ~(OVWR ? OVAL : (D1P | D2P));

endmodule
