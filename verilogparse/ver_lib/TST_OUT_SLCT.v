`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_OUT_SLCT.sch

module TST_OUT_SLCT #(
  parameter circuit = "subcirc"
)
(
  output wire OP,
  output wire ON,
  input wire VDD,VSS,
  input wire D1PN,
  input wire D1NN,
  input wire D2PN,
  input wire D2NN,
  input wire S0PN,
  input wire S0NN,
  input wire S1PN,
  input wire S1NN,
  input wire S2PN,
  input wire S2NN
);
wire S0N ;
wire S0P ;
wire S1N ;
wire S1P ;
wire S2N ;
wire S2P ;
wire D1N ;
wire D1P ;
wire D2N ;
wire D2P ;
wire ON_L ;
wire OP_L ;

OUT_SLCT #( .circuit( "sync" ) )  CELL (   D1P, D1N    ,   D2P, D2N    ,   S0P, S0N    ,   S1P, S1N    ,   S2P, S2N    ,   OP, ON    ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5 (  D1PN  ,  D1P  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6 (  D1NN  ,  D1N  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL7 (  D2PN  ,  D2P  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL8 (  D2NN  ,  D2N  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL9 (  S0PN  ,  S0P  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL10 (  S0NN  ,  S0N  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL11 (  S1PN  ,  S1P  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL12 (  S1NN  ,  S1N  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL13 (  S2PN  ,  S2P  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL14 (  S2NN  ,  S2N  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  OP  ,  OP_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  OP_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL101 (  ON  ,  ON_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  ON_L  ,  VSS  );
endmodule