`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_NA_BCD.sch

module TST_NA_BCD #(
  parameter circuit = "async"
)
(
  output wire OUT,
  input wire BN,
  input wire VDD,VSS,
  input wire AN,
  input wire CN,
  input wire DN
);
wire OUTN ;
wire A ;
wire B ;
wire C ;
wire D ;

DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5 (  AN  ,  A  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6 (  BN  ,  B  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL7 (  CN  ,  C  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL2 (  OUT  ,  OUTN  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  OUTN  ,  VSS  );
DG_NA_BCD #( .circuit( "async" ) )  X2 (  A  ,  B  ,  C  ,  D  ,  OUT  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL1 (  DN  ,  D  ,   { VDD,VSS}    );
endmodule