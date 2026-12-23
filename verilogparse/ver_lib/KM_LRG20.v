`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_LRG20.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_LRG20.sym

module KM_LRG20
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire LD,
  input wire [19:0] D,
  input wire INIT,
  input wire CLK,
  output wire [19:0] QP,
  output wire [19:0] QN,
  input wire VDD,VSS
);
wire CLKBF ;
wire LDBF ;

DG_LER_4X2 #( .circuit( "sync" ) )  LR_19 (  LDBF  ,  D[19]  ,  INIT  ,  CLKBF  ,  QP[19]  ,  QN[19]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_18 (  LDBF  ,  D[18]  ,  INIT  ,  CLKBF  ,  QP[18]  ,  QN[18]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_17 (  LDBF  ,  D[17]  ,  INIT  ,  CLKBF  ,  QP[17]  ,  QN[17]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_16 (  LDBF  ,  D[16]  ,  INIT  ,  CLKBF  ,  QP[16]  ,  QN[16]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_15 (  LDBF  ,  D[15]  ,  INIT  ,  CLKBF  ,  QP[15]  ,  QN[15]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_14 (  LDBF  ,  D[14]  ,  INIT  ,  CLKBF  ,  QP[14]  ,  QN[14]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_13 (  LDBF  ,  D[13]  ,  INIT  ,  CLKBF  ,  QP[13]  ,  QN[13]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_12 (  LDBF  ,  D[12]  ,  INIT  ,  CLKBF  ,  QP[12]  ,  QN[12]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_11 (  LDBF  ,  D[11]  ,  INIT  ,  CLKBF  ,  QP[11]  ,  QN[11]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_10 (  LDBF  ,  D[10]  ,  INIT  ,  CLKBF  ,  QP[10]  ,  QN[10]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_9 (  LDBF  ,  D[9]  ,  INIT  ,  CLKBF  ,  QP[9]  ,  QN[9]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_8 (  LDBF  ,  D[8]  ,  INIT  ,  CLKBF  ,  QP[8]  ,  QN[8]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_7 (  LDBF  ,  D[7]  ,  INIT  ,  CLKBF  ,  QP[7]  ,  QN[7]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_6 (  LDBF  ,  D[6]  ,  INIT  ,  CLKBF  ,  QP[6]  ,  QN[6]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_5 (  LDBF  ,  D[5]  ,  INIT  ,  CLKBF  ,  QP[5]  ,  QN[5]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_4 (  LDBF  ,  D[4]  ,  INIT  ,  CLKBF  ,  QP[4]  ,  QN[4]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_3 (  LDBF  ,  D[3]  ,  INIT  ,  CLKBF  ,  QP[3]  ,  QN[3]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_2 (  LDBF  ,  D[2]  ,  INIT  ,  CLKBF  ,  QP[2]  ,  QN[2]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_1 (  LDBF  ,  D[1]  ,  INIT  ,  CLKBF  ,  QP[1]  ,  QN[1]  ,   { VDD,VSS}    );
DG_LER_4X2 #( .circuit( "sync" ) )  LR_0 (  LDBF  ,  D[0]  ,  INIT  ,  CLKBF  ,  QP[0]  ,  QN[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  CKBFR1 (  CLK  ,  CLKBF  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  CKBFR2 (  LD  ,  LDBF  ,   { VDD,VSS}    );
endmodule