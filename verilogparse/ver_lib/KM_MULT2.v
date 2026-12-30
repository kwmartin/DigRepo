`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_MULT2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_MULT2.sym

module KM_MULT2
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [19:0] IN,
  input wire [3:0] K,
  input wire INIT,
  input wire CLK,
  output wire [23:0] OUT,
  input wire VDD,VSS
);
wire CLK1 ;
wire [23:0] M0_ ;
wire [3:0] K_ ;
wire [3:0] K__ ;
wire [3:0] K___ ;
wire [19:0] IN_ ;

KM_MULT201 #( .circuit( "subcirc" ) )  M0 (  IN_[19:0]   ,  INIT  ,  CLK1  ,  M0_[23:0]   ,   { VDD,VSS}    );
KM_MULTX4BTSB #( .circuit( "subcirc" ) )  M1 (  M0_[23:0]   ,  K___[3:0]   ,  INIT  ,  CLK1  ,  OUT[23:0]   ,   { VDD,VSS}    );
KM_RG4B #( .circuit( "sync" ) )  REG0 (  K_[3:0]   ,  INIT  ,  CLK1  ,  K__[3:0]   ,   { VDD,VSS}    );
KM_RG4B #( .circuit( "sync" ) )  REG1 (  K__[3:0]   ,  INIT  ,  CLK1  ,  K___[3:0]   ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_0 (  K[3]  ,  K_[3]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_1 (  K[2]  ,  K_[2]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2 (  K[1]  ,  K_[1]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_3 (  K[0]  ,  K_[0]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_4 (  K[3]  ,  K_[3]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_5 (  K[2]  ,  K_[2]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_6 (  K[1]  ,  K_[1]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_7 (  K[0]  ,  K_[0]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_8 (  K[3]  ,  K_[3]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_9 (  K[2]  ,  K_[2]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_10 (  K[1]  ,  K_[1]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_11 (  K[0]  ,  K_[0]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_12 (  K[3]  ,  K_[3]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_13 (  K[2]  ,  K_[2]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_14 (  K[1]  ,  K_[1]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_15 (  K[0]  ,  K_[0]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_16 (  K[3]  ,  K_[3]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_17 (  K[2]  ,  K_[2]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_18 (  K[1]  ,  K_[1]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_19 (  K[0]  ,  K_[0]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_19 (  IN[19]  ,  IN_[19]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_18 (  IN[18]  ,  IN_[18]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_17 (  IN[17]  ,  IN_[17]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_16 (  IN[16]  ,  IN_[16]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_15 (  IN[15]  ,  IN_[15]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_14 (  IN[14]  ,  IN_[14]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_13 (  IN[13]  ,  IN_[13]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_12 (  IN[12]  ,  IN_[12]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_11 (  IN[11]  ,  IN_[11]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_10 (  IN[10]  ,  IN_[10]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_9 (  IN[9]  ,  IN_[9]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_8 (  IN[8]  ,  IN_[8]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_7 (  IN[7]  ,  IN_[7]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_6 (  IN[6]  ,  IN_[6]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_5 (  IN[5]  ,  IN_[5]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_4 (  IN[4]  ,  IN_[4]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_3 (  IN[3]  ,  IN_[3]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_2 (  IN[2]  ,  IN_[2]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_1 (  IN[1]  ,  IN_[1]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_2_0 (  IN[0]  ,  IN_[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_20 (  CLK  ,  CLK1  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_21 (  CLK  ,  CLK1  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_22 (  CLK  ,  CLK1  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_23 (  CLK  ,  CLK1  ,   { VDD,VSS}    );
endmodule