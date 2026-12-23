`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_DLUX_7X2_CAL.sch

module TST_DLUX_7X2_CAL #(
  parameter circuit = "subcirc"
)
(
  output wire QP,
  output wire QN,
  input wire VDD,VSS,
  input wire U,
  input wire L,
  input wire LI,
  input wire D,
  input wire INIT,
  input wire Q0,
  input wire CLK
);
wire QN_L ;
wire QP_L ;

DG_DLUX_7X2 #( .circuit( "sync" ) )  FF (  U  ,  L  ,  LI  ,  D  ,  INIT  ,  Q0  ,  CLK  ,  QP  ,  QN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  QP  ,  QP_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  QP_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL101 (  QN  ,  QN_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  QN_L  ,  VSS  );
endmodule