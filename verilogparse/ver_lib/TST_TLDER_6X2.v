`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_TLDER_6X2.sch

module TST_TLDER_6X2 #(
  parameter circuit = "subcirc"
)
(
  output wire QP,
  output wire QN,
  input wire VDD,VSS,
  input wire L,
  input wire D,
  input wire T,
  input wire R,
  input wire CLK
);
wire QN_L ;
wire QP_L ;
wire CN ;
wire CP ;

DG_TDER_6X2 #( .circuit( "sync" ) )  FF (  L  ,  D  ,  T  ,  R  ,  CP  ,  CN  ,  QP  ,  QN  ,   { VDD,VSS}    );
DG_SNGL2DIFF_1X2 #( .circuit( "async" ) )  S2D (  CLK  ,  CP  ,  CN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  QP  ,  QP_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  QP_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL101 (  QN  ,  QN_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  QN_L  ,  VSS  );
endmodule