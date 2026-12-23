`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CORDIC6.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CORDIC6.sym

module CORDIC6 #(
  parameter circuit = "subcirc"
)
(
  input wire [23:0] ACM,
  input wire INIT,
  input wire CLK,
  output wire [23:0] X,
  output wire [23:0] Y,
  input wire VDD,VSS
);
wire [23:0] X0_ ;
wire XINVERT ;
wire [20:0] ACM_ ;
wire CLKB ;
wire REV ;
wire [2:0] SECTOR ;
wire SWP ;
wire SW ;
wire YINVERT ;
wire [23:0] Y0_ ;
wire [23:0] XS ;
wire [23:0] YS ;
wire [3:0] SL ;
wire [16:0] ZP ;
wire SWAP ;
wire SW_P ;
wire [3:0] SLCT ;
wire XINV ;

DG_BUF20_1X1 #( .circuit( "async" ) )  BUF1 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
KM_RGE4 #( .circuit( "sync" ) )  X3 (  SL[3:0]   ,  INIT  ,  CLKB  ,  SLCT[3:0]   ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG (  SWP  ,  INIT  ,  CLK  ,  SW_P  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  X7 (  SECTOR[0]  ,  SECTOR[1]  ,  SWP  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  X8 (  SECTOR[1]  ,  SECTOR[2]  ,  XINV  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XOR_3 (  ACM_[20]  ,  SECTOR[0]  ,  SL[3]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XOR_2 (  ACM_[19]  ,  SECTOR[0]  ,  SL[2]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XOR_1 (  ACM_[18]  ,  SECTOR[0]  ,  SL[1]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XOR_0 (  ACM_[17]  ,  SECTOR[0]  ,  SL[0]  ,   { VDD,VSS}    );
LOOK_UP_X0C24 #( .circuit( "sync" ) )  X9 (  SLCT[3:0]   ,  INIT  ,  CLKB  ,  X0_[23:0]   ,   { VDD,VSS}    );
LOOK_UP_Y0C24 #( .circuit( "sync" ) )  X4 (  SLCT[3:0]   ,  INIT  ,  CLKB  ,  Y0_[23:0]   ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  X5 (  ACM[23:0]   ,  INIT  ,  CLKB  ,   { SECTOR[2],SECTOR[1],SECTOR[0],ACM_[20],ACM_[19],ACM_[18],ACM_[17],ACM_[16],ACM_[15],ACM_[14],ACM_[13],ACM_[12],ACM_[11],ACM_[10],ACM_[9],ACM_[8],ACM_[7],ACM_[6],ACM_[5],ACM_[4],ACM_[3],ACM_[2],ACM_[1],ACM_[0]}    ,   { VDD,VSS}    );
KM_MX_2X24 #( .circuit( "async" ) )  RLSW (  SWAP  ,  Y0_[23:0]   ,  X0_[23:0]   ,  XS[23:0]   ,   { VDD,VSS}    );
KM_MX_2X24 #( .circuit( "async" ) )  QDSW (  SWAP  ,  X0_[23:0]   ,  Y0_[23:0]   ,  YS[23:0]   ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG3 (  SW_P  ,  INIT  ,  CLK  ,  SW  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  XUF2 (  SW  ,  SWAP  ,   { VDD,VSS}    );
CORDIC_R16B #( .circuit( "async" ) )  X6 (  ZP[16:0]   ,  REV  ,  XINVERT  ,  YINVERT  ,  XS[22:0]   ,  YS[22:0]   ,  INIT  ,  CLK  ,  X[23:0]   ,  Y[23:0]   ,   { VDD,VSS}    );
KM_RGE20 #( .circuit( "sync" ) )  X10 (   { XINV,SECTOR[2],SECTOR[1],ACM_[16],ACM_[15],ACM_[14],ACM_[13],ACM_[12],ACM_[11],ACM_[10],ACM_[9],ACM_[8],ACM_[7],ACM_[6],ACM_[5],ACM_[4],ACM_[3],ACM_[2],ACM_[1],ACM_[0]}    ,  INIT  ,  CLKB  ,   { XINVERT,YINVERT,REV,ZP[16],ZP[15],ZP[14],ZP[13],ZP[12],ZP[11],ZP[10],ZP[9],ZP[8],ZP[7],ZP[6],ZP[5],ZP[4],ZP[3],ZP[2],ZP[1],ZP[0]}    ,   { VDD,VSS}    );
endmodule