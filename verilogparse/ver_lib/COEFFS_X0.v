`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom16_lib/sch/COEFFS_X0.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom16_lib/sym/COEFFS_X0.sym

module COEFFS_X0
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  output wire [19:0] OUT15_,
  output wire [19:0] OUT14_,
  output wire [19:0] OUT13_,
  output wire [19:0] OUT12_,
  output wire [19:0] OUT11_,
  output wire [19:0] OUT10_,
  output wire [19:0] OUT9_,
  output wire [19:0] OUT8_,
  output wire [19:0] OUT7_,
  output wire [19:0] OUT6_,
  output wire [19:0] OUT5_,
  output wire [19:0] OUT4_,
  output wire [19:0] OUT3_,
  output wire [19:0] OUT2_,
  output wire [19:0] OUT1_,
  output wire [19:0] OUT0_,
  input wire VDD,VSS
);
WRD_FFD56 #( .circuit( "async" ) )  X0 (  OUT0_[19:0]   ,   { VDD,VSS}    );
WRD_FF868 #( .circuit( "async" ) )  X1 (  OUT1_[19:0]   ,   { VDD,VSS}    );
WRD_FE9A0 #( .circuit( "async" ) )  X2 (  OUT2_[19:0]   ,   { VDD,VSS}    );
WRD_FD108 #( .circuit( "async" ) )  X3 (  OUT3_[19:0]   ,   { VDD,VSS}    );
WRD_FAEAF #( .circuit( "async" ) )  X4 (  OUT4_[19:0]   ,   { VDD,VSS}    );
WRD_F82AA #( .circuit( "async" ) )  X5 (  OUT5_[19:0]   ,   { VDD,VSS}    );
WRD_F4D14 #( .circuit( "async" ) )  X6 (  OUT6_[19:0]   ,   { VDD,VSS}    );
WRD_F0E0E #( .circuit( "async" ) )  X7 (  OUT7_[19:0]   ,   { VDD,VSS}    );
WRD_EC5C0 #( .circuit( "async" ) )  X8 (  OUT8_[19:0]   ,   { VDD,VSS}    );
WRD_E7455 #( .circuit( "async" ) )  X9 (  OUT9_[19:0]   ,   { VDD,VSS}    );
WRD_E1A00 #( .circuit( "async" ) )  X10 (  OUT10_[19:0]   ,   { VDD,VSS}    );
WRD_DB6F9 #( .circuit( "async" ) )  X11 (  OUT11_[19:0]   ,   { VDD,VSS}    );
WRD_D4B7C #( .circuit( "async" ) )  X12 (  OUT12_[19:0]   ,   { VDD,VSS}    );
WRD_CD7CC #( .circuit( "async" ) )  X13 (  OUT13_[19:0]   ,   { VDD,VSS}    );
WRD_C5C31 #( .circuit( "async" ) )  X14 (  OUT14_[19:0]   ,   { VDD,VSS}    );
WRD_BD8F6 #( .circuit( "async" ) )  X15 (  OUT15_[19:0]   ,   { VDD,VSS}    );
endmodule