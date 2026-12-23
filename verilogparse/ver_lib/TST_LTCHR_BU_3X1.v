`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_LTCHR_BU_3X1.sch

module TST_LTCHR_BU_3X1 #(
  parameter circuit = "subcirc"
)
(
  output wire QP,
  input wire VDD,VSS,
  input wire D,
  input wire R,
  input wire CLK
);
wire QP_L ;

DG_LTCHR_3X1 #( .circuit( "sync" ) )  FF (  D  ,  R  ,  CLK  ,  QP  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  QP  ,  QP_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  QP_L  ,  VSS  );
endmodule