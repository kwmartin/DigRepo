`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_TDER_IN_6X2.sch

module TST_TDER_IN_6X2 #(
  parameter circuit = "subcirc"
)
(
  output wire QP1,
  output wire QN1,
  input wire CLK,
  input wire VDD,VSS,
  input wire INITIN,
  input wire TIN,
  input wire LIIN,
  input wire LIN
);
wire QN2 ;
wire QP2 ;
wire CN ;
wire CP ;
wire LI ;
wire L ;
wire T ;
wire net1 ;
wire net2 ;
wire net3 ;
wire net4 ;
wire INIT ;

DG_INV2_1X1 #( .circuit( "async" ) )  INV1 (  VSS  ,  QN2  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  QN2  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV2 (  VSS  ,  QP2  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  QP2  ,  VSS  );
DG_SNGL2DIFF_1X2 #( .circuit( "async" ) )  S1 (  CLK  ,  CP  ,  CN  ,   { VDD,VSS}    );
DG_TDER_6X2 #( .circuit( "sync" ) )  T1 (  L  ,  LI  ,  T  ,  INIT  ,  CP  ,  CN  ,  QP1  ,  QN1  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV3 (  net1  ,  L  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV4 (  LIN  ,  net1  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV5 (  net2  ,  LI  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV6 (  LIIN  ,  net2  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV7 (  net3  ,  T  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV8 (  TIN  ,  net3  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV9 (  net4  ,  INIT  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV10 (  INITIN  ,  net4  ,   { VDD,VSS}    );
endmodule