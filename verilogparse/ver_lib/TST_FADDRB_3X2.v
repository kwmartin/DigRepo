`include "TECH_DIG.inc"

module TST_FADDRB_3X2 #(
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
wire A ;
wire B ;
wire CIN ;

DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5 (  CINN  ,  CIN  ,   VDD, VSS    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6 (  AN  ,  A  ,   VDD, VSS    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL7 (  BN  ,  B  ,   VDD, VSS    );
FADDR_3X2 #( .circuit( "async" ) )  FADDR1 (  CIN  ,  A  ,  B  ,  SUM  ,  COUT  ,   VDD, VSS    );
endmodule