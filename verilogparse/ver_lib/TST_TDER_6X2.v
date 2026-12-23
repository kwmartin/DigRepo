`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_TDER_6X2.sch

module TST_TDER_6X2 #(
  parameter circuit = "subcirc"
)
(
  output wire QP1,
  output wire QN1,
  input wire CLK,
  input wire VDD,VSS,
  input wire INIT,
  input wire T,
  input wire LI,
  input wire L
);
wire QN2 ;
wire QP2 ;
wire CN ;
wire CP ;

DG_INV2_1X1 #( .circuit( "async" ) )  INV1 (  QP1  ,  QN2  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  QN2  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV2 (  QN1  ,  QP2  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  QP2  ,  VSS  );
DG_SNGL2DIFF_1X2 #( .circuit( "async" ) )  S1 (  CLK  ,  CP  ,  CN  ,   { VDD,VSS}    );
DG_TDER_6X2 #( .circuit( "sync" ) )  T1 (  L  ,  LI  ,  T  ,  INIT  ,  CP  ,  CN  ,  QP1  ,  QN1  ,   { VDD,VSS}    );
endmodule