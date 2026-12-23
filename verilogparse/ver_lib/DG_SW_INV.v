`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_SW_INV #(
  parameter circuit = "async"
) (ST,IN,OUT,VDD,VSS);
  input ST,IN,VDD,VSS;
  inout OUT;
  assign #(`SW_INV * `DLY_MLTPLY) 
      OUT = (ST == 1) ?  ~IN : 1'BZ;
endmodule
