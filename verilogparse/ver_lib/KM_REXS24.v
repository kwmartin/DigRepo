`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_REXS24.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_REXS24.sym

module KM_REXS24
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire CLK,
  input wire INIT,
  input wire [23:0] IN_,
  output wire [23:0] QN,
  output wire [23:0] QP,
  input wire [23:0] SET_,
  input wire VDD,VSS
);
wire CLKBF ;

DG_BUF16_1X1 #( .circuit( "async" ) )  CKBFR (  CLK  ,  CLKBF  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__23 (  IN_[23]  ,  INIT  ,  SET_[23]  ,  CLKBF  ,  QP[23]  ,  QN[23]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__22 (  IN_[22]  ,  INIT  ,  SET_[22]  ,  CLKBF  ,  QP[22]  ,  QN[22]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__21 (  IN_[21]  ,  INIT  ,  SET_[21]  ,  CLKBF  ,  QP[21]  ,  QN[21]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__20 (  IN_[20]  ,  INIT  ,  SET_[20]  ,  CLKBF  ,  QP[20]  ,  QN[20]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__19 (  IN_[19]  ,  INIT  ,  SET_[19]  ,  CLKBF  ,  QP[19]  ,  QN[19]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__18 (  IN_[18]  ,  INIT  ,  SET_[18]  ,  CLKBF  ,  QP[18]  ,  QN[18]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__17 (  IN_[17]  ,  INIT  ,  SET_[17]  ,  CLKBF  ,  QP[17]  ,  QN[17]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__16 (  IN_[16]  ,  INIT  ,  SET_[16]  ,  CLKBF  ,  QP[16]  ,  QN[16]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__15 (  IN_[15]  ,  INIT  ,  SET_[15]  ,  CLKBF  ,  QP[15]  ,  QN[15]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__14 (  IN_[14]  ,  INIT  ,  SET_[14]  ,  CLKBF  ,  QP[14]  ,  QN[14]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__13 (  IN_[13]  ,  INIT  ,  SET_[13]  ,  CLKBF  ,  QP[13]  ,  QN[13]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__12 (  IN_[12]  ,  INIT  ,  SET_[12]  ,  CLKBF  ,  QP[12]  ,  QN[12]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__11 (  IN_[11]  ,  INIT  ,  SET_[11]  ,  CLKBF  ,  QP[11]  ,  QN[11]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__10 (  IN_[10]  ,  INIT  ,  SET_[10]  ,  CLKBF  ,  QP[10]  ,  QN[10]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__9 (  IN_[9]  ,  INIT  ,  SET_[9]  ,  CLKBF  ,  QP[9]  ,  QN[9]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__8 (  IN_[8]  ,  INIT  ,  SET_[8]  ,  CLKBF  ,  QP[8]  ,  QN[8]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__7 (  IN_[7]  ,  INIT  ,  SET_[7]  ,  CLKBF  ,  QP[7]  ,  QN[7]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__6 (  IN_[6]  ,  INIT  ,  SET_[6]  ,  CLKBF  ,  QP[6]  ,  QN[6]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__5 (  IN_[5]  ,  INIT  ,  SET_[5]  ,  CLKBF  ,  QP[5]  ,  QN[5]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__4 (  IN_[4]  ,  INIT  ,  SET_[4]  ,  CLKBF  ,  QP[4]  ,  QN[4]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__3 (  IN_[3]  ,  INIT  ,  SET_[3]  ,  CLKBF  ,  QP[3]  ,  QN[3]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__2 (  IN_[2]  ,  INIT  ,  SET_[2]  ,  CLKBF  ,  QP[2]  ,  QN[2]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__1 (  IN_[1]  ,  INIT  ,  SET_[1]  ,  CLKBF  ,  QP[1]  ,  QN[1]  ,   { VDD,VSS}    );
DG_DEX_4X2 #( .circuit( "sync" ) )  DEX__0 (  IN_[0]  ,  INIT  ,  SET_[0]  ,  CLKBF  ,  QP[0]  ,  QN[0]  ,   { VDD,VSS}    );
endmodule