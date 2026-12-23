`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CNTRE4.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CNTRE4.sym

module CNTRE4 #(
  parameter circuit = "subcirc"
)
(
  input wire CNT,
  output wire COUT,
  input wire CP,CN,
  input wire [3:0] D,
  input wire INIT,
  input wire L,
  output wire [3:0] QN,
  output wire [3:0] QP,
  input wire VDD,VSS
);
wire ND1 ;
wire ND2 ;
wire ND3 ;
wire NR2 ;
wire NR3 ;
wire CNTN ;
wire T1 ;
wire T2 ;
wire T3 ;
wire CBN ;
wire CBP ;
wire N1143 ;

DG_NOR2_2X1 #( .circuit( "async" ) )  NOR4 (  CNTN  ,  NR2  ,  T3  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  NAND2 (  QN[0]  ,  NR3  ,  NR2  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR3 (  QP[1]  ,  QP[2]  ,  NR3  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV1 (  CNT  ,  CNTN  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR1 (  CNTN  ,  QP[0]  ,  T1  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR2 (  CNTN  ,  N1143  ,  T2  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  NAND1 (  QN[0]  ,  QN[1]  ,  N1143  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  NAND4 (  QN[0]  ,  ND2  ,  ND3  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR5 (  QP[1]  ,  ND1  ,  ND2  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  NAND3 (  QN[2]  ,  QN[3]  ,  ND1  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_0 (  ND3  ,  COUT  ,   { VDD,VSS}    );
DG_TDER_6X2 #( .circuit( "sync" ) )  TLD0 (  L  ,  D[0]  ,  CNT  ,  INIT  ,  CBP  ,  CBN  ,  QP[0]  ,  QN[0]  ,   { VDD,VSS}    );
DG_TDER_6X2 #( .circuit( "sync" ) )  TLD1 (  L  ,  D[1]  ,  T1  ,  INIT  ,  CBP  ,  CBN  ,  QP[1]  ,  QN[1]  ,   { VDD,VSS}    );
DG_TDER_6X2 #( .circuit( "sync" ) )  TLD2 (  L  ,  D[2]  ,  T2  ,  INIT  ,  CBP  ,  CBN  ,  QP[2]  ,  QN[2]  ,   { VDD,VSS}    );
DG_TDER_6X2 #( .circuit( "sync" ) )  TLD3 (  L  ,  D[3]  ,  T3  ,  INIT  ,  CBP  ,  CBN  ,  QP[3]  ,  QN[3]  ,   { VDD,VSS}    );
DG_DIFF_BFRE #( .circuit( "async" ) )  CBFR (  CNT  ,  CP  ,  CN  ,  CBP  ,  CBN  ,   { VDD,VSS}    );
endmodule