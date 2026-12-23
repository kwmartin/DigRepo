`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_MX_2X1.sch

module TST_MX_2X1 #(
  parameter circuit = "async"
)
(
  output wire OUT,
  input wire VDD,VSS,
  input wire [1:0] SN,
  input wire [1:0] DN
);
wire OUT_L ;
wire [1:0] D ;
wire [1:0] S ;

DG_MX_2X1 #( .circuit( "async" ) )  CELL (  S[1:0]   ,  D[1:0]   ,  OUT  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_1 (  SN[1]  ,  S[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5_0 (  SN[0]  ,  S[0]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_1 (  DN[1]  ,  D[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_0 (  DN[0]  ,  D[0]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  OUT  ,  OUT_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  OUT_L  ,  VSS  );
endmodule