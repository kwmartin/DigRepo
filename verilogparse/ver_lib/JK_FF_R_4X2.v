`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/diglib28/sch/JK_FF_R_4X2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/diglib28/sym/JK_FF_R_4X2.sym

module JK_FF_R_4X2
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire J,
  input wire K,
  input wire RST,
  input wire CLK,
  output wire Q,
  output wire NQ,
  input wire VDD,VSS
);
wire JK_MX ;
wire L0 ;
wire L1 ;
wire [1:0] net1 ;
wire [1:0] net2 ;
wire CLN ;
wire CLP ;

DG_INV1 #( .circuit( "async" ) )  INV_1 (  CLN  ,  CLP  ,   net1_1, net1_0    );
DG_INV1 #( .circuit( "async" ) )  INV_0 (  CLK  ,  CLN  ,   net2_1, net2_0    );
STD_LATCH_R_4X1 #( .circuit( "sync" ) )  LTCH_1 (  L0  ,  RST  ,  CLN  ,  CLP  ,  L1  ,   { VDD,VSS}    , VDD , VSS );
STD_LATCH_R_4X1 #( .circuit( "sync" ) )  LTCH_0 (  JK_MX  ,  RST  ,  CLP  ,  CLN  ,  L0  ,   { VDD,VSS}    , VDD , VSS );
endmodule