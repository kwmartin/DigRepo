`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_HADDRA.sch

module TST_HADDRA #(
  parameter circuit = "async"
)
(
  output wire SUM,
  output wire COUT,
  input wire VDD,VSS,
  input wire CINN,
  input wire AN
);
wire SN ;
wire A ;
wire CIN ;
wire CON ;

HADDRA #( .circuit( "async" ) )  HADDR (  CIN  ,  A  ,  SUM  ,  COUT  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5 (  CINN  ,  CIN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6 (  AN  ,  A  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL3 (  SUM  ,  SN  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  SN  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL2 (  COUT  ,  CON  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  CON  ,  VSS  );
endmodule