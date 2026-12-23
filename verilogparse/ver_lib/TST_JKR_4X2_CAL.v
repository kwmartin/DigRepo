`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_JKR_4X2_CAL.sch

module TST_JKR_4X2_CAL #(
  parameter circuit = "subcirc"
)
(
  output wire QP,
  output wire QN,
  input wire VDD,VSS,
  input wire J,
  input wire K,
  input wire R,
  input wire CLK
);
wire QN_L ;
wire QP_L ;

DG_JKR_4X2 #( .circuit( "sync" ) )  FF (  J  ,  K  ,  R  ,  CLK  ,  QP  ,  QN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  QP  ,  QP_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  QP_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL101 (  QN  ,  QN_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  QN_L  ,  VSS  );
endmodule