`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom16_lib/sch/COEFFS_X0C24.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom16_lib/sym/COEFFS_X0C24.sym

module COEFFS_X0C24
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
WRD24_7FF5FE #( .circuit( "async" ) )  X0 (  OUT0_[23:0]   ,   { VDD,VSS}    );
WRD24_7FA713 #( .circuit( "async" ) )  X1 (  OUT1_[23:0]   ,   { VDD,VSS}    );
WRD24_7F096F #( .circuit( "async" ) )  X2 (  OUT2_[23:0]   ,   { VDD,VSS}    );
WRD24_7E1D71 #( .circuit( "async" ) )  X3 (  OUT3_[23:0]   ,   { VDD,VSS}    );
WRD24_7CE3AC #( .circuit( "async" ) )  X4 (  OUT4_[23:0]   ,   { VDD,VSS}    );
WRD24_7B5CE1 #( .circuit( "async" ) )  X5 (  OUT5_[23:0]   ,   { VDD,VSS}    );
WRD24_798A02 #( .circuit( "async" ) )  X6 (  OUT6_[23:0]   ,   { VDD,VSS}    );
WRD24_776C2E #( .circuit( "async" ) )  X7 (  OUT7_[23:0]   ,   { VDD,VSS}    );
WRD24_7504B3 #( .circuit( "async" ) )  X8 (  OUT8_[23:0]   ,   { VDD,VSS}    );
WRD24_72550D #( .circuit( "async" ) )  X9 (  OUT9_[23:0]   ,   { VDD,VSS}    );
WRD24_6F5EE4 #( .circuit( "async" ) )  X10 (  OUT10_[23:0]   ,   { VDD,VSS}    );
WRD24_6C240B #( .circuit( "async" ) )  X11 (  OUT11_[23:0]   ,   { VDD,VSS}    );
WRD24_68A681 #( .circuit( "async" ) )  X12 (  OUT12_[23:0]   ,   { VDD,VSS}    );
WRD24_64E86D #( .circuit( "async" ) )  X13 (  OUT13_[23:0]   ,   { VDD,VSS}    );
WRD24_60EC1D #( .circuit( "async" ) )  X14 (  OUT14_[23:0]   ,   { VDD,VSS}    );
WRD24_5CB407 #( .circuit( "async" ) )  X15 (  OUT15_[23:0]   ,   { VDD,VSS}    );
endmodule