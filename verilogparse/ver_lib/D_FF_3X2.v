`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/diglib28/sch/D_FF_3X2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/diglib28/sym/D_FF_3X2.sym

module D_FF_3X2
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire D,
  input wire R,
  input wire CLK,
  output wire QP,
  output wire QN,
  input wire VDD,VSS
);
wire RBN ;
wire DN ;
wire L0 ;
wire L1 ;
wire CLN ;
wire CLP ;

DG_INV2_1X1 #( .circuit( "async" ) )  INV_0 (  CLK  ,  CLN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_1 (  CLN  ,  CLP  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_2 (  D  ,  DN  ,   { VDD,VSS}    );
DG_LTCHSN_4X1 #( .circuit( "sync" ) )  LTCH1 (  L0  ,  RBN  ,  CLN  ,  CLP  ,  L1  ,   { VDD,VSS}    );
DG_LTCHSN_4X1 #( .circuit( "sync" ) )  LTCH0 (  DN  ,  RBN  ,  CLP  ,  CLN  ,  L0  ,   { VDD,VSS}    );
DG_SNGL2DIFF_1X2 #( .circuit( "async" ) )  S2D (  L1  ,  QN  ,  QP  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_4 (  R  ,  RBN  ,   { VDD,VSS}    );
endmodule