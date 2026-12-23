`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_DIFF_BFRE.sch

module TST_DIFF_BFRE #(
  parameter circuit = "async"
)
(
  output wire OP,
  output wire ON,
  input wire VDD,VSS,
  input wire EN,
  input wire DPN,
  input wire DNN
);
wire DN ;
wire DP ;
wire E ;
wire ON_L ;
wire OP_L ;

DG_DIFF_BFRE #( .circuit( "async" ) )  CELL (  E  ,  DP  ,  DN  ,  OP  ,  ON  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5 (  EN  ,  E  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6 (  DPN  ,  DP  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL7 (  DNN  ,  DN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  OP  ,  OP_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  OP_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL101 (  ON  ,  ON_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  ON_L  ,  VSS  );
endmodule