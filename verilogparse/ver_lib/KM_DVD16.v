`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_DVD16.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_DVD16.sym

module KM_DVD16
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire ENB,
  input wire RST,
  input wire CLK,
  output wire [0:15] PH,
  input wire VDD,VSS
);
wire QN_0 ;
wire QN_1 ;
wire QP_0 ;
wire QP_1 ;
wire CN ;
wire CP ;

DG_DER_4X2 #( .circuit( "sync" ) )  X0 (  QN_1  ,  RST  ,  CP  ,  CN  ,  QP_0  ,  QN_0  ,   { VDD,VSS}    );
DG_DER_4X2 #( .circuit( "sync" ) )  X1 (  QP_0  ,  RST  ,  CP  ,  CN  ,  QP_1  ,  QN_1  ,   { VDD,VSS}    );
DG_DER_4X2 #( .circuit( "sync" ) )  D_0 (  PH[15]  ,  RST  ,  QP_1  ,  QN_1  ,  PH[0]  ,  PH[8]  ,   { VDD,VSS}    );
DG_DER_4X2 #( .circuit( "sync" ) )  D_1 (  PH[0]  ,  RST  ,  QP_1  ,  QN_1  ,  PH[1]  ,  PH[9]  ,   { VDD,VSS}    );
DG_DER_4X2 #( .circuit( "sync" ) )  D_2 (  PH[1]  ,  RST  ,  QP_1  ,  QN_1  ,  PH[2]  ,  PH[10]  ,   { VDD,VSS}    );
DG_DER_4X2 #( .circuit( "sync" ) )  D_3 (  PH[2]  ,  RST  ,  QP_1  ,  QN_1  ,  PH[3]  ,  PH[11]  ,   { VDD,VSS}    );
DG_DER_4X2 #( .circuit( "sync" ) )  D_4 (  PH[3]  ,  RST  ,  QP_1  ,  QN_1  ,  PH[4]  ,  PH[12]  ,   { VDD,VSS}    );
DG_DER_4X2 #( .circuit( "sync" ) )  D_5 (  PH[4]  ,  RST  ,  QP_1  ,  QN_1  ,  PH[5]  ,  PH[13]  ,   { VDD,VSS}    );
DG_DER_4X2 #( .circuit( "sync" ) )  D_6 (  PH[5]  ,  RST  ,  QP_1  ,  QN_1  ,  PH[6]  ,  PH[14]  ,   { VDD,VSS}    );
DG_DER_4X2 #( .circuit( "sync" ) )  D_7 (  PH[6]  ,  RST  ,  QP_1  ,  QN_1  ,  PH[7]  ,  PH[15]  ,   { VDD,VSS}    );
DG_SE2DIFF_1X2 #( .circuit( "async" ) )  S2DIFF (  CLK  ,  ENB  ,  CP  ,  CN  ,   { VDD,VSS}    );
endmodule