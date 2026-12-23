`define DLY_MLTPLY 1.0 // CHANGE FOR DIFFERENT TECHNOLOGIES
`define INIT_TIME 200 // THE TIME TO HOLD THE initial VALUES OF FLIP FLOPS TO HELP RESOLVE VALUES

// `include "TECH_DIG.inc"
`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_MXB4_3X1 #( parameter circuit = "async" ) (SN,A,B,OUT,VDD,VSS);
input SN,A,B,VDD,VSS;
output OUT;

   assign #(`MXB4 * `DLY_MLTPLY) OUT = ~SN & A | SN & B;

endmodule // KM_MXB4_3X1

`timescale 1ps/1fs
module KM_NAB_C2 #( parameter circuit = "async" ) (A,B,C,OUT,VDD,VSS);
input A,B,C,VDD,VSS;
output OUT;

   assign #(`NAB_C2 * `DLY_MLTPLY) OUT = ~(A & B | C);

endmodule

`timescale 1ps/1fs
module KM_NA_BC_BD #( parameter circuit = "async" ) (A,B,C,D,OUT,VDD,VSS);
input A,B,C,D,VDD,VSS;
output OUT;

   assign #(`NA_BC_BD * `DLY_MLTPLY) OUT = ~(A | B&(C | D));

endmodule

`timescale 1ps/1fs
module AB_AC_BC #( parameter circuit = "async" ) (A,B,C,OUT,VDD,VSS);
input A,B,C,VDD,VSS;
output OUT;

   assign #(`AB_AC_BC * `DLY_MLTPLY) OUT = (A&(B | C) | B&C);

endmodule

`timescale 1ps/1fs
module AB_ANC_BNC #( parameter circuit = "async" ) (A,B,C,OUT,VDD,VSS);
input A,B,C,VDD,VSS;
output OUT;

   assign #(`AB_ANC_BNC * `DLY_MLTPLY) OUT = (A&(B | ~C) | B&~C);

endmodule

`timescale 1ps/1fs
module KM_AND2_DIFF #( parameter circuit = "async" ) (AP,AN,BP,BN,OP,ON,VDD,VSS);
input AP,AN,BP,BN,VDD,VSS;
output OP,ON;

   assign #(`AND2_DIFF * `DLY_MLTPLY) OP = AP & BP;
   assign #(`AND2_DIFF * `DLY_MLTPLY) ON = ~(AP & BP);

endmodule

`timescale 1ps/1fs
module KM_OR2_DIFF #( parameter circuit = "async" ) (AP,AN,BP,BN,OP,ON,VDD,VSS);
input AP,AN,BP,BN,VDD,VSS;
output OP,ON;

   assign #(`OR2_DIFF * `DLY_MLTPLY) OP = AP | BP;
   assign #(`OR2_DIFF * `DLY_MLTPLY) ON = ~(AP | BP);

endmodule

`timescale 1ps/1fs
module KM_NAND2_DIFF #( parameter circuit = "async" ) (AP,AN,BP,BN,OP,ON,VDD,VSS);
input AP,AN,BP,BN,VDD,VSS;
output OP,ON;

   assign #(`NAND2_DIFF * `DLY_MLTPLY) OP = ~(AP & BP);
   assign #(`NAND2_DIFF * `DLY_MLTPLY) ON = AP & BP;

endmodule

`timescale 1ps/1fs
module KM_NOR2_DIFF #( parameter circuit = "async" ) (AP,AN,BP,BN,OP,ON,VDD,VSS);
input AP,AN,BP,BN,VDD,VSS;
output OP,ON;

   assign #(`NOR2_DIFF * `DLY_MLTPLY) OP = ~(AP | BP);
   assign #(`NOR2_DIFF * `DLY_MLTPLY) ON = AP | BP;

endmodule

`timescale 1ps/1fs
module KM_NAB_C_DIFF #( parameter circuit = "async" ) (AP,AN,BP,BN,CP,CN,OP,ON,VDD,VSS);
input AP,AN,BP,BN,CP,CN,VDD,VSS;
output OP,ON;

   assign #(`NAB_C_DIFF * `DLY_MLTPLY) OP = ~(AP & BP | CP);
   assign #(`NAB_C_DIFF * `DLY_MLTPLY) ON = (AP & BP | CP);

endmodule

`timescale 1ps/1fs
module KM_MX_DIFF #( parameter circuit = "async" ) (SP,SN,AP,AN,BP,BN,OP,ON,VDD,VSS);
input SP,SN,AP,AN,BP,BN,VDD,VSS;
output OP,ON;

   assign #(`MX_DIFF * `DLY_MLTPLY) OP = SP & AP | ~SP & BP;
   assign #(`MX_DIFF * `DLY_MLTPLY) ON = ~(SP & AP | ~SP & BP);

endmodule

`timescale 1ps/1fs
module KM_SPCL_DIFFMX #( parameter circuit = "async" ) (SP,SN,AP,AN,BP,BN,OP,ON,VDD,VSS);
input SP,SN,AP,AN,BP,BN,VDD,VSS;
output OP,ON;

   assign #(`MX_DIFF * `DLY_MLTPLY) OP = ~AP & (SP & AP | ~SP & BP);
   assign #(`MX_DIFF * `DLY_MLTPLY) ON = ~(SP & AP | ~SP & BP) | AP;

endmodule

`timescale 1ps/1fs
module KM_MX_1_8X1 #( parameter circuit = "async" ) (SP0,SP1,SP2,SP3,SP4,SP5,SP6,SP7,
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

  reg OUT;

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
      if (SP7 & ~SP6 & ~PDP) OUT <= DP7;
      if (PDP & ~SP7 & ~SP0) OUT <= BP;
    end

  assign OP = OUT;
  assign ON = ~OP;
endmodule // KM_MX_1_8X1

`timescale 1ps/1fs
module KM_MXDIFF_5X1 #( parameter circuit = "async" ) (SP0,SP1,SP2,SP3,SP4,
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

  reg OUT;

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
endmodule // KM_MXDIFF_5X1

`timescale 1ps/1fs
module CLK_SLCT #( parameter circuit = "async" ) (D1P,D1N,D2P,D2N,D3P,D3N,
          S1P,S1N,S2P,S2N,S3P,S3N,
          RP,RN,
          OP,ON,
          VDD,VSS);
input D1P,D1N,D2P,D2N,D3P,D3N,
    S1P,S1N,S2P,S2N,S3P,S3N,
    RP,RN,
    VDD,VSS;
output OP,ON;
wire OP, ON;

  specify
        (D1P,D1N,D2P,D2N,D3P,D3N,
        S1P,S1N,S2P,S2N,S3P,S3N,
        RP,RN *> OP,OP) = (`DLY_CLK_SLCT*`DLY_MLTPLY);
  endspecify

  reg OUT;

  always @(D1P,D1N,D2P,D2N,D3P,D3N,
        S1P,S1N,S2P,S2N,S3P,S3N,
        RP,RN)

    begin
      if (S1P & ~S2P & ~S3P & ~RP) OUT <= D1P;
      if (S2P & ~S1P & ~S3P & ~RP) OUT <= D2P;
      if (S3P & ~S1P & ~S2P & ~RP) OUT <= D3P;
      if (RP) OUT <= 1'B0;
    end

  assign OP = OUT;
  assign ON = ~OP;
endmodule // CLK_SLCT

`timescale 1ps/1fs
module CLK_SLCT2 #( parameter circuit = "async" ) (  D1P,D1N,D2P,D2N,
          S1P,S1N,S2P,S2N,
          RP,RN,
          OP,ON,
          VDD,VSS);
input D1P,D1N,D2P,D2N,
    S1P,S1N,S2P,S2N,
    RP,RN,
    VDD,VSS;
output OP,ON;
wire OP, ON;

  specify
      ( D1P,D1N,D2P,D2N,
        S1P,S1N,S2P,S2N,
        RP,RN *> OP,OP) = (`DLY_CLK_SLCT*`DLY_MLTPLY);
  endspecify

  reg OUT;

  always @( D1P,D1N,D2P,D2N,
        S1P,S1N,S2P,S2N,
        RP,RN)

    begin
      if (S1P & ~S2P & ~RP) OUT <= D1P;
      if (S2P & ~S1P & ~RP) OUT <= D2P;
      if (RP) OUT <= 1'B0;
    end

  assign OP = OUT;
  assign ON = ~OP;
endmodule // CLK_SLCT2

`timescale 1ps/1fs
module CLK_SLCT3 #( parameter circuit = "sync" ) (  D1P,D1N,D2P,D2N,
          S1P,S1N,S2P,S2N,
          OP,ON,
          VDD,VSS);
input D1P,D1N,D2P,D2N,
    S1P,S1N,S2P,S2N,
    VDD,VSS;
output OP,ON;
wire OP, ON;

  specify
      ( D1P,D1N,D2P,D2N,
        S1P,S1N,S2P,S2N
        *> OP,OP) = (`DLY_CLK_SLCT*`DLY_MLTPLY);
  endspecify

  reg OUT;

  always @( D1P,D1N,D2P,D2N,
        S1P,S1N,S2P,S2N
        )

    begin
      if (S1P & ~S2P) OUT <= D1P;
      if (S2P & ~S1P) OUT <= D2P;
    end

  assign OP = OUT;
  assign ON = ~OP;
endmodule // CLK_SLCT3

`timescale 1ps/1fs
module OUT_SLCT #( parameter circuit = "async" ) ( D1P,D1N,D2P,D2N,
          S0P,S0N,S1P,S1N,S2P,S2N,
          OP,ON,
          VDD,VSS);
input D1P,D1N,D2P,D2N,
    S0P,S0N,S1P,S1N,S2P,S2N,
    VDD,VSS;
output OP,ON;
wire OP, ON;

  specify
      ( D1P,D1N,D2P,D2N,
        S0P,S0N,S1P,S1N,S2P,S2N
        *> OP,OP) = (`DLY_CLK_SLCT*`DLY_MLTPLY);
  endspecify

  reg OUT;

  always @( D1P,D1N,D2P,D2N,
        S0P,S0N,S1P,S1N,S2P,S2N
        )

    begin
      if (S1P & ~S0P & ~S2P) OUT <= D1P;
      if (S2P & ~S0P & ~S1P) OUT <= D2P;
      if (S0P) OUT <= 1'B0;
      if (~S0P & ~S1P & ~S2P) OUT <= 1'B1;
    end

  assign OP = OUT;
  assign ON = ~OP;
endmodule // OUT_SLCT

`timescale 1ps/1fs
module CLOCK_SLCT #( parameter circuit = "sync" ) ( FSTP,FSTN,
          E0P,E0N,
          SAP,SAN,
          SBP,SBN,
          AP,AN,
          BP,BN,
          OP,ON,
          VDD,VSS);
input FSTP,FSTN,
    E0P,E0N,
    SAP,SAN,
    SBP,SBN,
    AP,AN,
    BP,BN,
    VDD,VSS;
output OP,ON;
wire OP, ON;

  specify
      ( FSTP,FSTN,
        E0P,E0N,
        SAP,SAN,
        SBP,SBN,
        AP,AN,
        BP,BN
        *> OP,OP) = (`DLY_CLK_SLCT*`DLY_MLTPLY);
  endspecify

  reg OUT;

  always @( FSTP,FSTN,
        E0P,E0N,
        SAP,SAN,
        SBP,SBN,
        AP,AN,
        BP,BN
        )

    begin
      if (SAP & ~SBP) OUT <= AP;
      if (SBP & ~SAP & ~E0P) OUT <= BP;
      if (E0P & ~FSTP) OUT <= 1'B0;
    end

  assign OP = OUT;
  assign ON = ~OP;
endmodule // CLOCK_SLCT

`timescale 1ps/1fs
module MX3X1_DIFF #( parameter circuit = "async" ) ( D0P,D0N,D1P,D1N,D2P,D2N,
          S0P,S0N,S1P,S1N,S2P,S2N,
          OP,ON,
          VDD,VSS);
input D0P,D0N,D1P,D1N,D2P,D2N,
    S0P,S0N,S1P,S1N,S2P,S2N,
    VDD,VSS;
output OP,ON;
wire OP, ON;

  specify
      ( D0P,D0N,D1P,D1N,D2P,D2N,
        S0P,S0N,S1P,S1N,S2P,S2N
        *> OP,OP) = (`MX3X1*`DLY_MLTPLY);
  endspecify

  reg OUT;

  always @( D0P,D0N,D1P,D1N,D2P,D2N,
        S0P,S0N,S1P,S1N,S2P,S2N
        )

    begin
      if (S0P & ~S1P & ~S2P) OUT <= D0P;
      if (S1P & ~S0P & ~S2P) OUT <= D1P;
      if (S2P & ~S0P & ~S1P) OUT <= D2P;
      if (~S0P & ~S1P & ~S2P) OUT <= 1'B1;
    end

  assign OP = OUT;
  assign ON = ~OP;
endmodule // MX3X1_DIFF

`timescale 1ps/1fs
module KM_ENBL_BFR #( parameter circuit = "async" ) (DP,DN,PDP,PDN,QP,QN,VDD,VSS);
input DP,DN,PDP,PDN,VDD,VSS;
output QP,QN;

assign #(`ENBL_BFR * `DLY_MLTPLY)
    QP = (PDP == 0) ? DP : 1'B0,
    QN = (PDP == 0) ? ~DP : 1'B1;

endmodule // KM_ENBL_BFR

`timescale 1ps/1fs
module KM_ENBL_BFRB #( parameter circuit = "async" ) (DP,DN,PD,QP,QN,VDD,VSS);
input DP,DN,PD,VDD,VSS;
output QP,QN;

assign #(`ENBL_BFR * `DLY_MLTPLY)
    QP = (PD == 0) ? DP : 1'B0,
    QN = (PD == 0) ? ~DP : 1'B1;

endmodule // KM_ENBL_BFRB

`timescale 1ps/1fs
module ENBL_BFRC #( parameter circuit = "async" ) (DP,DN,ENP,ENN,QP,QN,VDD,VSS);
input DP,DN,ENP,ENN,VDD,VSS;
output QP,QN;

assign #(`ENBL_BFR * `DLY_MLTPLY)
    QP = (ENP == 1) ? DP : 1'B0,
    QN = (ENP == 1) ? ~DP : 1'B1;

endmodule // ENBL_BFRC

`timescale 1ps/1fs
module KM_BFR_ENBL #( parameter circuit = "async" ) (IN,ENBL,OUT,VDD,VSS);
input IN,ENBL,VDD,VSS;
output OUT;

assign #(`BFR_ENBL * `DLY_MLTPLY)
    OUT = (ENBL == 1) ? IN : 1'B0;

endmodule // KM_BFR_ENBL

`timescale 1ps/1fs
module DG_SW_INV #( parameter circuit = "async" ) (ST,IN,OUT,VDD,VSS);
input ST,IN,VDD,VSS;
inout OUT;
assign #(`SW_INV * `DLY_MLTPLY) 
    OUT = (ST == 1) ?  ~IN : 1'BZ;
endmodule // DG_SW_INV

// `timescale 1ps/1fs
// module KM_DEGLITCH (RIP,RIN,QIP,QIN,RP,RN,QP,QN,VDD,VSS);
// input RIP,RIN,QIP,QIN,VDD,VSS;
// output RP,RN,QP,QN;

// assign #(`DEGLITCH_BFR * `DLY_MLTPLY)
//  QP = QIP,
//  QN = QIN,
//     RP = RIP,
//     RN = RIN;

// endmodule

`timescale 1ps/1fs
module KM_DEGLITCH #( parameter circuit = "async" ) (RIP,RIN,QIP,QIN,RP,RN,QP,QN,VDD,VSS);
input RIP,RIN,QIP,QIN,VDD,VSS;
output RP,RN,QP,QN;

  reg RSTATE, QSTATE;

  specify
    (RIP, RIN, QIP, QIP *> RP, RN, QP, QN) = (`DEGLITCH_BFR*`DLY_MLTPLY);
  endspecify

  initial begin
    RSTATE = 0;
    QSTATE = 0;
  end

  always @(RIP, RIN, QIP, QIN)
    begin
    if ($time < `INIT_TIME)
      begin
      RSTATE = 0;
      QSTATE = 0;
      end
    else
      begin
      if (RIP & QIN) RSTATE <= 1;
      if (RIN & QIP) RSTATE <= 0;
      if (QIP & RIP) QSTATE <= 1;
      if (QIN & RIN) QSTATE <= 0;
      end
    end

  assign RP = RSTATE;
  assign RN = ~RSTATE;
  assign QP = QSTATE;
  assign QN = ~QSTATE;


endmodule // KM_DEGLITCH

`timescale 1ps/1fs
module KM_DVD2Q_DIFF #( parameter circuit = "sync" ) (R,CP,CN,ROP,RON,QOP,QON,VDD,VSS);
input R,CP,CN,VDD,VSS;
output ROP,RON,QOP,QON;
reg RP,RN,QP,QN;

  assign ROP = RP;
  assign RON = RN;
  assign QOP = QP;
  assign QON = QN;

  specify 
    (R,CP,CN *> ROP,RON,QOP,QON) = (`DVD2_C2Q*`DLY_MLTPLY);
  endspecify

  initial // CLOCK GENERATOR
    begin
    RP = 0;
    RN = 1;
    QP = 0;
    QN = 1;
    end

  always @(posedge CP or R)
    begin
    if (R)
      begin
        RP <= 0;
      RN <= 1;
      QP <= 0;
      QN <=1;
      end
    else
      begin
      QP <= RP;
      QN <= RN;
        end
    end

   always @(negedge CP)
    begin
    if (R)
      begin
        RP <= 0;
      RN <= 1;
      QP <= 0;
      QN <=1;
      end
    else
      begin
      RP <= ~RP;
      RN <= ~RN;
        end
    end

endmodule

`timescale 1ps/1fs
module KM_DRQ_DIFF #( parameter circuit = "sync" ) (DP, DN, R,CP,CN,ROP,RON,QOP,QON,VDD,VSS);
input DP, DN, R,CP,CN,VDD,VSS;
output ROP,RON,QOP,QON;
reg RP,RN,QP,QN;

  assign ROP = RP;
  assign RON = RN;
  assign QOP = QP;
  assign QON = QN;

  specify 
    (DP,DN,R,CP,CN *> ROP,RON,QOP,QON) = (`DVD2_C2Q*`DLY_MLTPLY);
  endspecify

  initial // CLOCK GENERATOR
    begin
    RP = 0;
    RN = 1;
    QP = 0;
    QN = 1;
    end

  always @(posedge CP or R)
    begin
    if (R)
      begin
        RP <= 0;
      RN <= 1;
      QP <= 0;
      QN <=1;
      end
    else
      begin
      RP <= DP;
      RN <= DN;
        end
    end

   always @(negedge CP)
    begin
    if (R)
      begin
        RP <= 0;
      RN <= 1;
      QP <= 0;
      QN <=1;
      end
    else
      begin
      QP <= RP;
      QN <= RN;
        end
    end

endmodule // KM_DRQ_DIFF

`timescale 1ps/1fs
module DVD2_QD #( parameter circuit = "sync" ) (CP,CN,ROP,RON,QOP,QON,VDD,VSS);
input CP,CN,VDD,VSS;
output ROP,RON,QOP,QON;
reg RP,RN,QP,QN;

  assign ROP = RP;
  assign RON = RN;
  assign QOP = QP;
  assign QON = QN;

  specify 
    (CP,CN *> ROP,RON,QOP,QON) = (`DVD2_C2Q*`DLY_MLTPLY);
  endspecify

  initial // CLOCK GENERATOR
    begin
    RP = 0;
    RN = 1;
    QP = 0;
    QN = 1;
    end

  always @(posedge CP)
    begin
    QP <= RP;
    QN <= RN;
    end

   always @(negedge CP)
    begin
    RP <= ~RP;
    RN <= ~RN;
    end

endmodule

`timescale 1ps/1fs
module DG_LTCHB_DIFF #( parameter circuit = "sync" ) (DP,DN,RP,RN,CP,CN,QOP,QON,VDD,VSS);
  input DP,DN,RP,RN,CP,CN;
  output QOP,QON;
  input VDD,VSS;
  
  reg QP, QN;

  assign QOP = QP;
  assign QON = QN;

  specify 
    (CP,CN,DP,DN *> QOP) = (40 * `DLY_MLTPLY);
    (CP,CN,DP,DN *> QON) = (40 * `DLY_MLTPLY);
  endspecify

  initial begin
    QP = 0;
    QN = 0;
  end

  always @(DP or CP or DN or CN or RP) begin
      if (RP) begin
      QP <= 0;
      QN <= 1;
      end
    else if (CP & ~CN) begin
      QP <= DP;
      QN <= ~DP;
    end
  end

endmodule

`timescale 1ps/1fs
module CAP_LD2 #( parameter circuit = "async" ) (PH0,PH1,PH2,PH3,PH4,PH5,PH6,PH7,VDD,VSS);
input PH0,PH1,PH2,PH3,PH4,PH5,PH6,PH7,VDD,VSS;
endmodule

`timescale 1ps/1fs
module KM_CAP #( parameter circuit = "async" ) (ND1,ND2);
input ND1,ND2;
endmodule

`timescale 1ps/1fs
module KM_CAPN #( parameter circuit = "async" ) (ND,VSSA);
input ND,VSSA;
endmodule

`timescale 1ps/1fs
module NMOSCAP_18 #( parameter circuit = "async" ) (P,N);
input P,N;
endmodule

`timescale 1ps/1fs
module CAPLD_OUT #( parameter circuit = "async" ) (ND1,VDD,VSS);
input ND1,VDD,VSS;
endmodule

`timescale 1ps/1fs
module CAPLD_IN #( parameter circuit = "async" ) (ND1,VDD,VSS);
input ND1,VDD,VSS;
endmodule

`timescale 1ps/1fs
module CAPLD_DIFF #( parameter circuit = "async" ) (NDP,NDN,VDD,VSS);
input NDP,NDN,VDD,VSS;
endmodule

`timescale 1ps/1fs
module KM_DIFF2SNGL #( parameter circuit = "async" ) (INP,INN,PD,IBIAS,OUT,VDD,VSS);
input INP,INN,PD,IBIAS,VDD,VSS;
output OUT;

  assign #(`DIFF2SNGL * `DLY_MLTPLY) OUT = ~PD & INP;

endmodule

`timescale 1ps/1fs
module KM_BUF_HYST #( parameter circuit = "async" ) (IN,OUT,VDD,VSS);
input IN,VDD,VSS;
output OUT;

    buf #(`BUF_HYST * `DLY_MLTPLY) (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_HV2LV #( parameter circuit = "async" ) (IN,OUT,VDDH,VDD,VSS);
input IN,VDDH,VDD,VSS;
output OUT;

    buf #(`HV2LV * `DLY_MLTPLY) (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_LV2HV #( parameter circuit = "async" ) (IN,OUT,VDDH,VDD,VSS);
input IN,VDDH,VDD,VSS;
output OUT;

    buf #(`LV2HV * `DLY_MLTPLY) (OUT,IN);

endmodule

`timescale 1ps/1fs
module KM_SLTCH #( parameter circuit = "sync" ) (D,SN,INIT,CP,CN,QP,QN,VDD,VSS);
  input D,SN,INIT,CP,CN,VDD,VSS;
  output QP,QN;

  reg STR;
  
  assign QN = ~STR;
  assign QP = STR;

  initial begin
      STR = 0;
  end

   always @(INIT)
    begin
      STR <= #(`L7_C2Q*`DLY_MLTPLY) ~SN;
    end

  always @(D or CP or CN or posedge INIT or SN)
    begin
    if (INIT || ~SN)
      begin
      STR <= #(`L7_C2Q*`DLY_MLTPLY) ~SN;
      end
    else
      begin
      if (CP & ~CN) STR <= #(`L7_C2Q*`DLY_MLTPLY) D;
      end
    end

endmodule

`timescale 1ps/1fs
module KM_DLY_UP #( parameter circuit = "async" ) (IN,OUT,VDD,VSS);
input IN,VDD,VSS;
output OUT;


  specify
    (IN *> OUT) = (`BF_DLY_UP * `DLY_MLTPLY, `BF_DLY_DN * `DLY_MLTPLY);
  endspecify


  buf (OUT,IN);

endmodule

`timescale 1ps/1fs
module KM_DLY #( parameter circuit = "async" ) (IN,OUT,VDD,VSS);
input IN,VDD,VSS;
output OUT;

  buf #(`BF_DLY_UP * `DLY_MLTPLY) (OUT,IN);

endmodule

`timescale 1ps/1fs
module KM_PRPLGC #( parameter circuit = "async" ) (D1P,D1N,D2P,D2N,OVWR,OVAL,OUTP,OUTN,VDD,VSS);
input D1P,D1N,D2P,D2N,OVWR,OVAL,VDD,VSS;
output OUTP,OUTN;

   assign #(`PRPLGC * `DLY_MLTPLY) OUTP = OVWR ? OVAL : (D1P | D2P);
   assign #(`PRPLGC * `DLY_MLTPLY) OUTN = ~(OVWR ? OVAL : (D1P | D2P));

endmodule

`timescale 1ps/1fs
module VOTER #( parameter circuit = "async" ) (PLS1,PLS2,NEG1,NEG2,OP,ON,VDD,VSS);
input PLS1,PLS2,NEG1,NEG2,VDD,VSS;
output OP,ON;

   assign #(`VOTER * `DLY_MLTPLY) OP = (PLS1 | PLS2) & NEG1 & NEG2;
   assign #(`VOTER * `DLY_MLTPLY) ON = ~((PLS1 | PLS2) & NEG1 & NEG2);

endmodule

`timescale 1ps/1fs
module EXOR_DIFF #( parameter circuit = "async" ) (AP,AN,BP,BN,OP,ON,VDD,VSS);
input AP,AN,BP,BN,VDD,VSS;
output OP,ON;

   assign #(`EXOR_DIFF * `DLY_MLTPLY) OP = AP & ~BP | ~AP & BP;
   assign #(`EXOR_DIFF * `DLY_MLTPLY) ON = ~(AP & ~BP | ~AP & BP);

endmodule

`timescale 1ps/1fs

// module BUF_BIAS_VAMS(PD, RT0, RT1, RT2, RT3, RT4, RT5, RT6, IBS0, IBS1, VBN, VBP, VDDA, VSSA);

//  input PD, RT0, RT1, RT2, RT3, RT4, RT5, RT6, IBS0, IBS1, VBN, VBP, VDDA, VSSA;

//  endmodule // BUF_BIAS_VAMS

`timescale 1ps/1fs
module RES #( parameter circuit = "async", parameter VALUE = 1 ) (P, N);   // VALUE: the SPICE resistance, not used here (designer, 2026-11-18)
input P;
output N;

    buf (N,P);

endmodule

`timescale 1ps/1fs
module CAP1 #( parameter circuit = "async" ) (EQ2, EQ1, EQ0, DP, DN, VDD ,VSS);
input EQ2, EQ1, EQ0, DP, DN, VDD ,VSS;
endmodule

`timescale 1ps/1fs
module DG_BSMX8 #( parameter circuit = "async" ) (SLCT, A7, A6, A5, A4, A3, A2, A1, A0,
            B7, B6, B5, B4, B3, B2, B1, B0,
            O7, O6, O5, O4, O3, O2, O1, O0,
            VDD, VSS);

  input SLCT, A7, A6, A5, A4, A3, A2, A1, A0,
      B7, B6, B5, B4, B3, B2, B1, B0,
      VDD, VSS;

  output wire O7, O6, O5, O4, O3, O2, O1, O0;
  
  specify
    (SLCT, A7, A6, A5, A4, A3, A2, A1, A0,
        B7, B6, B5, B4, B3, B2, B1, B0 *>
        O7, O6, O5, O4, O3, O2, O1, O0) = (`MX_1_8X1*`DLY_MLTPLY); // NOT ACCURATE
  endspecify

  assign {O7, O6, O5, O4, O3, O2, O1, O0} = SLCT ? {A7, A6, A5, A4, A3, A2, A1, A0} :
                            {B7, B6, B5, B4, B3, B2, B1, B0};

endmodule
