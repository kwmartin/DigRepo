`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_INC16.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_INC16.sym

module TST_INC16
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [15:0] A,
  input wire INC,
  output wire [15:0] S,
  input wire VDD,VSS
);
wire CO ;

KM_INC16 #( .circuit( "async" ) )  XINC (  A[15:0]   ,  INC  ,  S[15:0]   ,  CO  ,   { VDD,VSS}    );
endmodule