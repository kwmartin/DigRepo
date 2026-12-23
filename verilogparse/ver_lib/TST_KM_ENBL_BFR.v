`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_KM_ENBL_BFR.sch

module TST_KM_ENBL_BFR #(
  parameter circuit = "async"
)
(
  output wire QP,
  output wire QN,
  input wire VDD,VSS,
  input wire DPN,
  input wire DNN,
  input wire PDPN,
  input wire PDNN
);
wire QN_L ;
wire PDN ;
wire PDP ;
wire QP_L ;
wire DN ;
wire DP ;

KM_ENBL_BFR #( .circuit( "async" ) )  CELL (   DP, DN    ,   PDP, PDN    ,   QP, QN    ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5 (  DPN  ,  DP  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6 (  DNN  ,  DN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL7 (  PDPN  ,  PDP  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL8 (  PDNN  ,  PDN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  QP  ,  QP_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  QP_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL101 (  QN  ,  QN_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  QN_L  ,  VSS  );
endmodule