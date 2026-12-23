`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_NAC_AD_BC_BD.sch

module TST_NAC_AD_BC_BD #(
  parameter circuit = "async"
)
(
  output wire OUT,
  input wire VDD,VSS,
  input wire AN,
  input wire BN,
  input wire CN,
  input wire DN
);
wire OUT_L ;
wire A ;
wire B ;
wire C ;
wire D ;

DG_NAC_AD_BC_BD #( .circuit( "async" ) )  CELL (  A  ,  B  ,  C  ,  D  ,  OUT  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5 (  AN  ,  A  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6 (  BN  ,  B  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL7 (  CN  ,  C  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL8 (  DN  ,  D  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  OUT  ,  OUT_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  OUT_L  ,  VSS  );
endmodule