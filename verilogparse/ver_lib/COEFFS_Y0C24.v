`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom16_lib/sch/COEFFS_Y0C24.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom16_lib/sym/COEFFS_Y0C24.sym

module COEFFS_Y0C24
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  output wire [23:0] OUT15_,
  output wire [23:0] OUT14_,
  output wire [23:0] OUT13_,
  output wire [23:0] OUT12_,
  output wire [23:0] OUT11_,
  output wire [23:0] OUT10_,
  output wire [23:0] OUT9_,
  output wire [23:0] OUT8_,
  output wire [23:0] OUT7_,
  output wire [23:0] OUT6_,
  output wire [23:0] OUT5_,
  output wire [23:0] OUT4_,
  output wire [23:0] OUT3_,
  output wire [23:0] OUT2_,
  output wire [23:0] OUT1_,
  output wire [23:0] OUT0_,
  input wire VDD,VSS
);
WRD24_03242A #( .circuit( "async" ) )  X0 (  OUT0_[23:0]   ,   { VDD,VSS}    );
WRD24_096A8E #( .circuit( "async" ) )  X1 (  OUT1_[23:0]   ,   { VDD,VSS}    );
WRD24_0FAB23 #( .circuit( "async" ) )  X2 (  OUT2_[23:0]   ,   { VDD,VSS}    );
WRD24_15E20E #( .circuit( "async" ) )  X3 (  OUT3_[23:0]   ,   { VDD,VSS}    );
WRD24_1C0B7B #( .circuit( "async" ) )  X4 (  OUT4_[23:0]   ,   { VDD,VSS}    );
WRD24_22239B #( .circuit( "async" ) )  X5 (  OUT5_[23:0]   ,   { VDD,VSS}    );
WRD24_2826AE #( .circuit( "async" ) )  X6 (  OUT6_[23:0]   ,   { VDD,VSS}    );
WRD24_2E10FE #( .circuit( "async" ) )  X7 (  OUT7_[23:0]   ,   { VDD,VSS}    );
WRD24_33DEE4 #( .circuit( "async" ) )  X8 (  OUT8_[23:0]   ,   { VDD,VSS}    );
WRD24_398CCD #( .circuit( "async" ) )  X9 (  OUT9_[23:0]   ,   { VDD,VSS}    );
WRD24_3F1738 #( .circuit( "async" ) )  X10 (  OUT10_[23:0]   ,   { VDD,VSS}    );
WRD24_447ABA #( .circuit( "async" ) )  X11 (  OUT11_[23:0]   ,   { VDD,VSS}    );
WRD24_49B401 #( .circuit( "async" ) )  X12 (  OUT12_[23:0]   ,   { VDD,VSS}    );
WRD24_4EBFD3 #( .circuit( "async" ) )  X13 (  OUT13_[23:0]   ,   { VDD,VSS}    );
WRD24_539B14 #( .circuit( "async" ) )  X14 (  OUT14_[23:0]   ,   { VDD,VSS}    );
WRD24_5842C5 #( .circuit( "async" ) )  X15 (  OUT15_[23:0]   ,   { VDD,VSS}    );
endmodule