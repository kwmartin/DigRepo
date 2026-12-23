`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_EMX_4X1.sch

module TST_EMX_4X1 #(
  parameter circuit = "async"
)
(
  output wire OUT,
  input wire VDD,VSS,
  input wire ENBLN,
  input wire [3:0] SN,
  input wire [3:0] DN
);
wire ENBL ;
wire OUT_L ;
wire [3:0] D ;
wire [3:0] S ;

DG_EMX_4X1 #( .circuit( "async" ) )  CELL (  ENBL  ,  S[3:0]   ,  D[3:0]   ,  OUT  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5 (  ENBLN  ,  ENBL  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_3 (  SN[3]  ,  S[3]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_2 (  SN[2]  ,  S[2]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_1 (  SN[1]  ,  S[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6_0 (  SN[0]  ,  S[0]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL7_3 (  DN[3]  ,  D[3]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL7_2 (  DN[2]  ,  D[2]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL7_1 (  DN[1]  ,  D[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL7_0 (  DN[0]  ,  D[0]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  OUT  ,  OUT_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  OUT_L  ,  VSS  );
endmodule