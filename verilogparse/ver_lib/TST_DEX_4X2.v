`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_DEX_4X2.sch

module TST_DEX_4X2 #(
  parameter circuit = "subcirc"
)
(
  output wire QP1,
  output wire QN1,
  input wire CLK,
  input wire VDD,VSS,
  input wire INIT,
  input wire D,
  input wire D0
);
wire QN2 ;
wire QP2 ;

DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL1 (  QP1  ,  QN2  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  QN2  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL2 (  QN1  ,  QP2  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  QP2  ,  VSS  );
DG_DEX_4X2 #( .circuit( "sync" ) )  X2 (  D  ,  INIT  ,  D0  ,  CLK  ,  QP1  ,  QN1  ,   { VDD,VSS}    );
endmodule