`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_SE2DIFFB_1X2.sch

module TST_SE2DIFFB_1X2 #(
  parameter circuit = "async"
)
(
  input wire INN,
  input wire VDD,VSS,
  input wire EN
);
wire IN ;
wire ON ;
wire OP ;
wire E ;

DG_SE2DIFF_1X2 #( .circuit( "async" ) )  SE2DIFF (  IN  ,  E  ,  OP  ,  ON  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5 (  EN  ,  E  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL6 (  INN  ,  IN  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "1.8F" ) )  CLD2 (  ON  ,  VSS  );
CAP #( .circuit( "async" ), .value( "1.8F" ) )  CLD1 (  OP  ,  VSS  );
endmodule