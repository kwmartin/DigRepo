`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_OSC_BFR_GF.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_OSC_BFR_GF.sym

module KM_OSC_BFR_GF
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [0:3] PHP,
  input wire [0:3] PHN,
  output wire [0:3] PHP_,
  output wire [0:3] PHN_,
  input wire VDD,VSS
);
DG_DIFF_BFR #( .circuit( "async" ) )  BFR2 (  PHP[2]  ,  PHN[2]  ,  PHP_[2]  ,  PHN_[2]  ,   { VDD,VSS}    );
DG_DIFF_BFR #( .circuit( "async" ) )  BFR0 (  PHP[0]  ,  PHN[0]  ,  PHP_[0]  ,  PHN_[0]  ,   { VDD,VSS}    );
DG_DIFF_BFR #( .circuit( "async" ) )  BFR1 (  PHP[1]  ,  PHN[1]  ,  PHP_[1]  ,  PHN_[1]  ,   { VDD,VSS}    );
DG_DIFF_BFR #( .circuit( "async" ) )  BFR3 (  PHP[3]  ,  PHN[3]  ,  PHP_[3]  ,  PHN_[3]  ,   { VDD,VSS}    );
endmodule