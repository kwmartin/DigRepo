`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_SE2DIFF_1X2.sch

module TST_SE2DIFF_1X2 #(
  parameter circuit = "async"
)
(
  input wire IN,
  input wire VDD,VSS,
  input wire E
);
wire ONP ;
wire OPN ;
wire ON ;
wire OP ;

DG_SE2DIFF_1X2 #( .circuit( "async" ) )  SE2DIFF (  IN  ,  E  ,  OP  ,  ON  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL1 (  OP  ,  OPN  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  OPN  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL2 (  ON  ,  ONP  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  ONP  ,  VSS  );
endmodule