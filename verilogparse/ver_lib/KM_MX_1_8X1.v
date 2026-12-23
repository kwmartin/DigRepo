`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_MX_1_8X1 #(
  parameter circuit = "async"
) (SP0,SP1,SP2,SP3,SP4,SP5,SP6,SP7,
          SN0,SN1,SN2,SN3,SN4,SN5,SN6,SN7,
          DP0,DP1,DP2,DP3,DP4,DP5,DP6,DP7,
          DN0,DN1,DN2,DN3,DN4,DN5,DN6,DN7,
          BP,BN,
          PDP,PDN,
          OP,ON,
          VDD,VSS);

  input SP0,SP1,SP2,SP3,SP4,SP5,SP6,SP7,
      SN0,SN1,SN2,SN3,SN4,SN5,SN6,SN7,
      DP0,DP1,DP2,DP3,DP4,DP5,DP6,DP7,
      DN0,DN1,DN2,DN3,DN4,DN5,DN6,DN7,
      BP,BN,
      PDP,PDN,
      VDD,VSS;
  output OP,ON;

  reg OUT;

// assign #(`MX_1_8X1 * `DLY_MLTPLY)
//     OP = (SP0 & ~SP7) ? DP0 : 1'BZ,
//     OP = (SP1 & ~SP0) ? DP1 : 1'BZ,
//     OP = (SP2 & ~SP1) ? DP2 : 1'BZ,
//     OP = (SP3 & ~SP2) ? DP3 : 1'BZ,
//     OP = (SP4 & ~SP3) ? DP4 : 1'BZ,
//     OP = (SP5 & ~SP4) ? DP5 : 1'BZ,
//     OP = (SP6 & ~SP5) ? DP6 : 1'BZ,
//     OP = (SP7 & ~SP6) ? DP7 : 1'BZ,
//     OP = (PDP == 1) ? 1'B0 : 1'BZ;

// assign ON = ~OP;

  specify
    (SP0,SP1,SP2,SP3,SP4,SP5,SP6,SP7,
        SN0,SN1,SN2,SN3,SN4,SN5,SN6,SN7,
        DP0,DP1,DP2,DP3,DP4,DP5,DP6,DP7,
        DN0,DN1,DN2,DN3,DN4,DN5,DN6,DN7,
        BP,BN,
        PDP,PDN *> OP,OP) = (`MX_1_8X1*`DLY_MLTPLY);
  endspecify

  always @(SP0,SP1,SP2,SP3,SP4,SP5,SP6,SP7,
        SN0,SN1,SN2,SN3,SN4,SN5,SN6,SN7,
        DP0,DP1,DP2,DP3,DP4,DP5,DP6,DP7,
        DN0,DN1,DN2,DN3,DN4,DN5,DN6,DN7,
        BP,BN,
        PDP,PDN)

    begin
      if (SP0 & ~SP7 & ~SP1) OUT <= DP0;
      if (SP1 & ~SP0 & ~SP2) OUT <= DP1;
      if (SP2 & ~SP1 & ~SP3) OUT <= DP2;
      if (SP3 & ~SP2 & ~SP4) OUT <= DP3;
      if (SP4 & ~SP3 & ~SP5) OUT <= DP4;
      if (SP5 & ~SP4 & ~SP6) OUT <= DP5;
      if (SP6 & ~SP5 & ~SP7) OUT <= DP6;
      if (SP7 & ~SP6 & ~SP0) OUT <= DP7;
    end

  assign OP = OUT;
  assign ON = ~OP;
endmodule
