`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_SNGL2DIFF_1X2.sch

module TST_SNGL2DIFF_1X2 #(
  parameter circuit = "async"
)
(
  output wire OUTP,
  output wire OUTN,
  input wire VDD,VSS,
  input wire INN
);
wire IN ;
wire OUTN_L ;
wire OUTP_L ;

DG_SNGL2DIFF_1X2 #( .circuit( "async" ) )  CELL (  IN  ,  OUTP  ,  OUTN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL5 (  INN  ,  IN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  OUTP  ,  OUTP_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  OUTP_L  ,  VSS  );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL101 (  OUTN  ,  OUTN_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD2 (  OUTN_L  ,  VSS  );
endmodule