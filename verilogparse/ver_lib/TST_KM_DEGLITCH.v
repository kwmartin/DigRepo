`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_KM_DEGLITCH.sch

module TST_KM_DEGLITCH #(
  parameter circuit = "subcirc"
)
(
  output wire RP,
  output wire RN,
  output wire QP,
  output wire QN,
  input wire VDD,VSS,
  input wire RIPN,
  input wire RINN,
  input wire QIPN,
  input wire QINN
);
wire QN_L ;
wire QIN ;
wire QIP ;
wire QP_L ;
wire RIN ;
wire RIP ;
wire RN_L ;
wire RP_L ;

KM_DEGLITCH #( .circuit( "sync" ) )  CELL (   RIP, RIN    ,   QIP, QIN    ,   RP, RN    ,   QP, QN    ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5 (  RIPN  ,  RIP  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6 (  RINN  ,  RIN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL7 (  QIPN  ,  QIP  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL8 (  QINN  ,  QIN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  RP  ,  RP_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  RP_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL101 (  RN  ,  RN_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  RN_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL102 (  QP  ,  QP_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD3 (  QP_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL103 (  QN  ,  QN_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD4 (  QN_L  ,  VSS  );
endmodule