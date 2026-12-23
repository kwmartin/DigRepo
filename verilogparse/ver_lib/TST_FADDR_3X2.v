`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_FADDR_3X2.sch

module TST_FADDR_3X2 #(
  parameter circuit = "async"
)
(
  output wire SUM,
  output wire COUT,
  input wire BN,
  input wire VDD,VSS,
  input wire AN,
  input wire CINN
);
wire SN ;
wire A ;
wire B ;
wire CIN ;
wire CON ;

FADDR_3X2 #( .circuit( "async" ) )  FADDR (  CIN  ,  A  ,  B  ,  SUM  ,  COUT  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5 (  CINN  ,  CIN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6 (  AN  ,  A  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL7 (  BN  ,  B  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL3 (  SUM  ,  SN  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  SN  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL2 (  COUT  ,  CON  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  CON  ,  VSS  );
endmodule