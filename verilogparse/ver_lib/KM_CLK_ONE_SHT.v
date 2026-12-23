`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_CLK_ONE_SHT.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_CLK_ONE_SHT.sym

module KM_CLK_ONE_SHT
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire CLK,
  output wire QN,
  output wire QP,
  input wire RST,
  input wire UPD,
  input wire VDD,VSS
);
wire N1 ;
wire N2 ;
wire UPDN ;
wire AND5 ;

DG_AND2_2X1 #( .circuit( "async" ) )  AND0 (  N1  ,  UPD  ,  AND5  ,   { VDD,VSS}    );
DG_NOR1_2X1 #( .circuit( "async" ) )  NOR1 (  N1  ,  UPDN  ,  N2  ,   { VDD,VSS}    );
DG_NOR1_3X1 #( .circuit( "async" ) )  NOR0 (  QP  ,  N2  ,  RST  ,  N1  ,   { VDD,VSS}    );
DG_JKR_4X2 #( .circuit( "sync" ) )  JKR (  AND5  ,  QP  ,  RST  ,  CLK  ,  QP  ,  QN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  RINV (  UPD  ,  UPDN  ,   { VDD,VSS}    );
endmodule