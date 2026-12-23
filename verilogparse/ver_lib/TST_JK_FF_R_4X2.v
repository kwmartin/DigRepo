`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_JK_FF_R_4X2.sch

module TST_JK_FF_R_4X2 #(
  parameter circuit = "subcirc"
)
(
  output wire Q,
  output wire NQ,
  input wire VDD,VSS,
  input wire J,
  input wire K,
  input wire RST,
  input wire CLK
);
wire Q_L ;
wire NQ_L ;

DG_JKR_4X2 #( .circuit( "sync" ) )  FF (  J  ,  K  ,  RST  ,  CLK  ,  Q  ,  NQ  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL101 (  Q  ,  Q_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  Q_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  NQ  ,  NQ_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  NQ_L  ,  VSS  );
endmodule