`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_BFR_ENBL #(
  parameter circuit = "async"
) (IN,ENBL,OUT,VDD,VSS);
  input IN,ENBL,VDD,VSS;
  output OUT;

  assign #(`BFR_ENBL * `DLY_MLTPLY)
      OUT = (ENBL == 1) ? IN : 1'B0;

endmodule
