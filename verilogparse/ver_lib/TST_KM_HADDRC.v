`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_KM_HADDRC.sch

module TST_KM_HADDRC #(
  parameter circuit = "async"
)
(
  output wire SUM,
  output wire COUT,
  input wire VDD,VSS,
  input wire CINN,
  input wire AN,
  input wire ZERON
);
wire ZERO ;
wire SUM_L ;
wire COUT_L ;
wire A ;
wire CIN ;

HADDRC #( .circuit( "async" ) )  CELL (  CIN  ,  A  ,  ZERO  ,  SUM  ,  COUT  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6 (  CINN  ,  CIN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL7 (  AN  ,  A  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5 (  ZERON  ,  ZERO  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  SUM  ,  SUM_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  SUM_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL101 (  COUT  ,  COUT_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  COUT_L  ,  VSS  );
endmodule