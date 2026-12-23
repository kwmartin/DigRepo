`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom16_lib/sch/COEFFS_X0C.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom16_lib/sym/COEFFS_X0C.sym

module COEFFS_X0C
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
WRD_FFEBF #( .circuit( "async" ) )  X0 (  OUT0_[19:0]   ,   { VDD,VSS}    );
WRD_FF4E2 #( .circuit( "async" ) )  X1 (  OUT1_[19:0]   ,   { VDD,VSS}    );
WRD_FE12D #( .circuit( "async" ) )  X2 (  OUT2_[19:0]   ,   { VDD,VSS}    );
WRD_FC3AD #( .circuit( "async" ) )  X3 (  OUT3_[19:0]   ,   { VDD,VSS}    );
WRD_F9C75 #( .circuit( "async" ) )  X4 (  OUT4_[19:0]   ,   { VDD,VSS}    );
WRD_F6B9B #( .circuit( "async" ) )  X5 (  OUT5_[19:0]   ,   { VDD,VSS}    );
WRD_F3140 #( .circuit( "async" ) )  X6 (  OUT6_[19:0]   ,   { VDD,VSS}    );
WRD_EED85 #( .circuit( "async" ) )  X7 (  OUT7_[19:0]   ,   { VDD,VSS}    );
WRD_EA096 #( .circuit( "async" ) )  X8 (  OUT8_[19:0]   ,   { VDD,VSS}    );
WRD_E4AA1 #( .circuit( "async" ) )  X9 (  OUT9_[19:0]   ,   { VDD,VSS}    );
WRD_DEBDC #( .circuit( "async" ) )  X10 (  OUT10_[19:0]   ,   { VDD,VSS}    );
WRD_D8481 #( .circuit( "async" ) )  X11 (  OUT11_[19:0]   ,   { VDD,VSS}    );
WRD_D14D0 #( .circuit( "async" ) )  X12 (  OUT12_[19:0]   ,   { VDD,VSS}    );
WRD_C9D0D #( .circuit( "async" ) )  X13 (  OUT13_[19:0]   ,   { VDD,VSS}    );
WRD_C1D83 #( .circuit( "async" ) )  X14 (  OUT14_[19:0]   ,   { VDD,VSS}    );
WRD_B9680 #( .circuit( "async" ) )  X15 (  OUT15_[19:0]   ,   { VDD,VSS}    );
endmodule