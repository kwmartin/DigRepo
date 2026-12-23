`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_MXN2_3X1.sch

module TST_MXN2_3X1 #(
  parameter circuit = "async"
)
(
  output wire OUT,
  input wire VDD,VSS,
  input wire AN,
  input wire BN,
  input wire SN
);
wire OUT_L ;
wire A ;
wire B ;
wire S ;

DG_MXN2_3X1 #( .circuit( "async" ) )  CELL (  S  ,  A  ,  B  ,  OUT  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6 (  AN  ,  A  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL7 (  BN  ,  B  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5 (  SN  ,  S  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  OUT  ,  OUT_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  OUT_L  ,  VSS  );
endmodule