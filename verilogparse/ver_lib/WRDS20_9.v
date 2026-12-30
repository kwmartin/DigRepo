`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom8x20_lib/sch/WRDS20_9.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom8x20_lib/sym/WRDS20_9.sym

module WRDS20_9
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
ROM20_WRD_810560 #( .circuit( "async" ) )  WRD0 (  OUT0_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_814626 #( .circuit( "async" ) )  WRD1 (  OUT1_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_818662 #( .circuit( "async" ) )  WRD2 (  OUT2_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_822667 #( .circuit( "async" ) )  WRD3 (  OUT3_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_826641 #( .circuit( "async" ) )  WRD4 (  OUT4_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_830583 #( .circuit( "async" ) )  WRD5 (  OUT5_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_834495 #( .circuit( "async" ) )  WRD6 (  OUT6_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_838375 #( .circuit( "async" ) )  WRD7 (  OUT7_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_842224 #( .circuit( "async" ) )  WRD8 (  OUT8_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_846040 #( .circuit( "async" ) )  WRD9 (  OUT9_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_857299 #( .circuit( "async" ) )  WRD12 (  OUT12_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_860988 #( .circuit( "async" ) )  WRD13 (  OUT13_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_849825 #( .circuit( "async" ) )  WRD10 (  OUT10_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_853578 #( .circuit( "async" ) )  WRD11 (  OUT11_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_864644 #( .circuit( "async" ) )  WRD14 (  OUT14_[19:0]   ,   { VDD,VSS}    );
ROM20_WRD_868268 #( .circuit( "async" ) )  WRD15 (  OUT15_[19:0]   ,   { VDD,VSS}    );
endmodule