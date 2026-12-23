`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_SW_INV.sch

module TST_SW_INV #(
  parameter circuit = "async"
)
(
  output wire OUT,
  input wire VDD,VSS,
  input wire INN,
  input wire SN
);
wire IN ;
wire OUT_L ;
wire S ;

DG_SW_INV #( .circuit( "async" ) )  CELL (  S  ,  IN  ,  OUT  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6 (  INN  ,  IN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5 (  SN  ,  S  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  OUT  ,  OUT_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  OUT_L  ,  VSS  );
endmodule