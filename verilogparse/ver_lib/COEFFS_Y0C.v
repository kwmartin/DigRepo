`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom16_lib/sch/COEFFS_Y0C.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom16_lib/sym/COEFFS_Y0C.sym

module COEFFS_Y0C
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
WRD_06485 #( .circuit( "async" ) )  X0 (  OUT0_[19:0]   ,   { VDD,VSS}    );
WRD_12D52 #( .circuit( "async" ) )  X1 (  OUT1_[19:0]   ,   { VDD,VSS}    );
WRD_1F564 #( .circuit( "async" ) )  X2 (  OUT2_[19:0]   ,   { VDD,VSS}    );
WRD_2BC42 #( .circuit( "async" ) )  X3 (  OUT3_[19:0]   ,   { VDD,VSS}    );
WRD_3816F #( .circuit( "async" ) )  X4 (  OUT4_[19:0]   ,   { VDD,VSS}    );
WRD_44473 #( .circuit( "async" ) )  X5 (  OUT5_[19:0]   ,   { VDD,VSS}    );
WRD_504D6 #( .circuit( "async" ) )  X6 (  OUT6_[19:0]   ,   { VDD,VSS}    );
WRD_5C21F #( .circuit( "async" ) )  X7 (  OUT7_[19:0]   ,   { VDD,VSS}    );
WRD_67BDC #( .circuit( "async" ) )  X8 (  OUT8_[19:0]   ,   { VDD,VSS}    );
WRD_73199 #( .circuit( "async" ) )  X9 (  OUT9_[19:0]   ,   { VDD,VSS}    );
WRD_7E2E7 #( .circuit( "async" ) )  X10 (  OUT10_[19:0]   ,   { VDD,VSS}    );
WRD_88F57 #( .circuit( "async" ) )  X11 (  OUT11_[19:0]   ,   { VDD,VSS}    );
WRD_93680 #( .circuit( "async" ) )  X12 (  OUT12_[19:0]   ,   { VDD,VSS}    );
WRD_9D7FA #( .circuit( "async" ) )  X13 (  OUT13_[19:0]   ,   { VDD,VSS}    );
WRD_A7362 #( .circuit( "async" ) )  X14 (  OUT14_[19:0]   ,   { VDD,VSS}    );
WRD_B0858 #( .circuit( "async" ) )  X15 (  OUT15_[19:0]   ,   { VDD,VSS}    );
endmodule