`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom8x20_lib/sch/WRDS20_3.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom8x20_lib/sym/WRDS20_3.sym

module WRDS20_3
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  output wire [19:0] OUT0_,
  output wire [19:0] OUT1_,
  output wire [19:0] OUT2_,
  output wire [19:0] OUT3_,
  output wire [19:0] OUT4_,
  output wire [19:0] OUT5_,
  output wire [19:0] OUT6_,
  output wire [19:0] OUT7_,
  output wire [19:0] OUT8_,
  output wire [19:0] OUT9_,
  output wire [19:0] OUT10_,
  output wire [19:0] OUT11_,
  output wire [19:0] OUT12_,
  output wire [19:0] OUT13_,
  output wire [19:0] OUT14_,
  output wire [19:0] OUT15_,
  input wire VDD,VSS
);
ROM20_WRD_304385 #( .circuit( "async" ) )  WRD0 (  OUT0_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_310536 #( .circuit( "async" ) )  WRD1 (  OUT1_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_316676 #( .circuit( "async" ) )  WRD2 (  OUT2_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_322803 #( .circuit( "async" ) )  WRD3 (  OUT3_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_328919 #( .circuit( "async" ) )  WRD4 (  OUT4_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_335022 #( .circuit( "async" ) )  WRD5 (  OUT5_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_341112 #( .circuit( "async" ) )  WRD6 (  OUT6_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_347190 #( .circuit( "async" ) )  WRD7 (  OUT7_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_353254 #( .circuit( "async" ) )  WRD8 (  OUT8_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_359305 #( .circuit( "async" ) )  WRD9 (  OUT9_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_377377 #( .circuit( "async" ) )  WRD12 (  OUT12_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_383373 #( .circuit( "async" ) )  WRD13 (  OUT13_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_365343 #( .circuit( "async" ) )  WRD10 (  OUT10_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_371367 #( .circuit( "async" ) )  WRD11 (  OUT11_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_389354 #( .circuit( "async" ) )  WRD14 (  OUT14_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_395320 #( .circuit( "async" ) )  WRD15 (  OUT15_[19:0]   ,   { VDD,VSS}    );
endmodule