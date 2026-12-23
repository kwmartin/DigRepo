`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/ACCUM6.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/ACCUM6.sym

module ACCUM6 #(
  parameter circuit = "subcirc"
)
(
  input wire [35:0] FRQ,
  input wire INIT,
  input wire CLK,
  output wire [23:0] ACM,
  input wire VDD,VSS
);
wire CLKB ;
wire P0R ;
wire P1R ;
wire [15:0] ADDR1R_ ;
wire [16:0] R1R_ ;
wire [19:0] ADDR0R_ ;
wire ZRO ;
wire C0R ;
wire C1R ;
wire G0R ;
wire G1R ;

CLA20 #( .circuit( "async" ) )  ADDR0R (  FRQ[35:16]   ,  ACM[23:4]   ,  R1R_[16]  ,  C0R  ,  G0R  ,  P0R  ,  ADDR0R_[19:0]   ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  BUF1 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
CLA16 #( .circuit( "async" ) )  ADDR1R (  FRQ[15:0]   ,  R1R_[15:0]   ,  ZRO  ,  C1R  ,  G1R  ,  P1R  ,  ADDR1R_[15:0]   ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  X5 (   { ADDR0R_[19],ADDR0R_[18],ADDR0R_[17],ADDR0R_[16],ADDR0R_[15],ADDR0R_[14],ADDR0R_[13],ADDR0R_[12],ADDR0R_[11],ADDR0R_[10],ADDR0R_[9],ADDR0R_[8],ADDR0R_[7],ADDR0R_[6],ADDR0R_[5],ADDR0R_[4],ADDR0R_[3],ADDR0R_[2],ADDR0R_[1],ADDR0R_[0],R1R_[15],R1R_[14],R1R_[13],R1R_[12]}    ,  INIT  ,  CLKB  ,  ACM[23:0]   ,   { VDD,VSS}    );
KM_RGE17 #( .circuit( "sync" ) )  REG1R (   { C1R,ADDR1R_[15],ADDR1R_[14],ADDR1R_[13],ADDR1R_[12],ADDR1R_[11],ADDR1R_[10],ADDR1R_[9],ADDR1R_[8],ADDR1R_[7],ADDR1R_[6],ADDR1R_[5],ADDR1R_[4],ADDR1R_[3],ADDR1R_[2],ADDR1R_[1],ADDR1R_[0]}    ,  INIT  ,  CLKB  ,  R1R_[16:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  X1 (  ZRO  ,   { VDD,VSS}    );
endmodule