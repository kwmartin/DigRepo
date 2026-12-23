`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/cstmdig28/sch/DLEUX_7X2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/cstmdig28/sym/DLEUX_7X2.sym

module DLEUX_7X2
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire U,
  input wire L,
  input wire LI,
  input wire D,
  input wire INIT,
  input wire Q0,
  input wire CLK,
  output wire QP,
  output wire QN,
  input wire VDD,VSS
);
wire L_0 ;
wire L_1 ;
wire CN ;
wire CP ;
wire IN ;
wire IP ;
wire L0_IN ;
wire SN ;
wire E ;
wire DIN ;
wire N511 ;

DG_SNGL2DIFF_1X2 #( .circuit( "async" ) )  S2D (  L_1  ,  QP  ,  QN  ,   { VDD,VSS}    );
DG_MXN1_3X1 #( .circuit( "async" ) )  MX1 (  L  ,  LI  ,  D  ,  DIN  ,   { VDD,VSS}    );
DG_MXN1_3X1 #( .circuit( "async" ) )  MX2 (  U  ,  DIN  ,  N511  ,  L0_IN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_2 (  L_1  ,  N511  ,   { VDD,VSS}    );
DG_LTCHSN_6X1 #( .circuit( "sync" ) )  LO (  L0_IN  ,  SN  ,   IP, IN    ,   CP, CN    ,  L_0  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_5 (  Q0  ,  SN  ,   { VDD,VSS}    );
DG_LTCHSN_6X1 #( .circuit( "sync" ) )  L1 (  L_0  ,  SN  ,   IP, IN    ,   CN, CP    ,  L_1  ,   { VDD,VSS}    );
DG_SE2DIFF_1X2 #( .circuit( "async" ) )  S1 (  CLK  ,  E  ,  CP  ,  CN  ,   { VDD,VSS}    );
DG_SNGL2DIFF_1X2 #( .circuit( "async" ) )  S2 (  INIT  ,  IP  ,  IN  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  EXOR (  L0_IN  ,  L_1  ,  E  ,   { VDD,VSS}    );
endmodule