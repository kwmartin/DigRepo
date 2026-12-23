`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_REGS18.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_REGS18.sym

module KM_REGS18
#(
  parameter spiceprefix = X,
  parameter circuit = "sync"
)
(
  input wire CLK,
  input wire INIT,
  input wire [17:0] IN_,
  output wire [17:0] QN,
  output wire [17:0] QP,
  input wire VDD,VSS
);
wire CLKBF ;

DG_BUF8_1X1 #( .circuit( "async" ) )  CKBFR (  CLK  ,  CLKBF  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__17 (  IN_[17]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[17]  ,  QN[17]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__16 (  IN_[16]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[16]  ,  QN[16]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__15 (  IN_[15]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[15]  ,  QN[15]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__14 (  IN_[14]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[14]  ,  QN[14]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__13 (  IN_[13]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[13]  ,  QN[13]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__12 (  IN_[12]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[12]  ,  QN[12]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__11 (  IN_[11]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[11]  ,  QN[11]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__10 (  IN_[10]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[10]  ,  QN[10]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__9 (  IN_[9]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[9]  ,  QN[9]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__8 (  IN_[8]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[8]  ,  QN[8]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__7 (  IN_[7]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[7]  ,  QN[7]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__6 (  IN_[6]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[6]  ,  QN[6]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__5 (  IN_[5]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[5]  ,  QN[5]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__4 (  IN_[4]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[4]  ,  QN[4]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__3 (  IN_[3]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[3]  ,  QN[3]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__2 (  IN_[2]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[2]  ,  QN[2]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__1 (  IN_[1]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[1]  ,  QN[1]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX__0 (  IN_[0]  ,  INIT  ,  VSS  ,  CLKBF  ,  QP[0]  ,  QN[0]  ,   { VDD,VSS}    );
endmodule