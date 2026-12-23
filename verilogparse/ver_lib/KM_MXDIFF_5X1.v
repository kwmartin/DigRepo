`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_MXDIFF_5X1 (SP0,SP1,SP2,SP3,SP4,
          SN0,SN1,SN2,SN3,SN4,
          DP0,DP1,DP2,DP3,DP4,
          DN0,DN1,DN2,DN3,DN4,
          PDP,PDN,
          OP,ON,
          VDD,VSS);

  input SP0,SP1,SP2,SP3,SP4,
      SN0,SN1,SN2,SN3,SN4,
      DP0,DP1,DP2,DP3,DP4,
      DN0,DN1,DN2,DN3,DN4,
      PDP,PDN,
      VDD,VSS;
  output OP,ON;
  wire OP, ON;

  reg OUT;

// assign #(`MX_1_8X1 * `DLY_MLTPLY)
//     OP = (SP0 & ~SP7) ? DP0 : 1'BZ,
//     OP = (SP1 & ~SP0) ? DP1 : 1'BZ,
//     OP = (SP2 & ~SP1) ? DP2 : 1'BZ,
//     OP = (SP3 & ~SP2) ? DP3 : 1'BZ,
//     OP = (SP4 & ~SP3) ? DP4 : 1'BZ,
//     OP = (PDP == 1) ? 1'B0 : 1'BZ;

// assign ON = ~OP;

  specify
    (SP0,SP1,SP2,SP3,SP4,
        SN0,SN1,SN2,SN3,SN4,
        DP0,DP1,DP2,DP3,DP4,
        DN0,DN1,DN2,DN3,DN4,
        PDP,PDN *> OP,OP) = (`MXDIFF_5X1*`DLY_MLTPLY);
  endspecify

  always @(SP0,SP1,SP2,SP3,SP4,
        SN0,SN1,SN2,SN3,SN4,
        DP0,DP1,DP2,DP3,DP4,
        DN0,DN1,DN2,DN3,DN4,
        PDP,PDN)

    begin
      if (SP0 & ~SP4 & ~SP1 & ~PDP) OUT <= DP0;
      if (SP1 & ~SP0 & ~SP2 & ~PDP) OUT <= DP1;
      if (SP2 & ~SP1 & ~SP3 & ~PDP) OUT <= DP2;
      if (SP3 & ~SP2 & ~SP4 & ~PDP) OUT <= DP3;
      if (SP4 & ~SP3 & ~SP0 & ~PDP) OUT <= DP4;
      if (PDP) OUT <= 1'B0;
    end

  assign OP = OUT;
  assign ON = ~OP;
endmodule
