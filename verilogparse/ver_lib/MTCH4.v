`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/MTCH4.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/MTCH4.sym

module MTCH4 #(
  parameter circuit = "async"
)
(
  input wire [3:0] A,
  input wire [3:0] B,
  input wire CLK,
  output wire CP,
  output wire CN,
  input wire VDD,VSS
);
wire A0 ;
wire A1 ;
wire A2 ;
wire A3 ;
wire B0 ;
wire B1 ;
wire B3 ;
wire X0 ;
wire X1 ;
wire X2 ;
wire X3 ;
wire ENBL ;

DG_EXNOR1_2X1 #( .circuit( "async" ) )  X2 (  A0  ,  B0  ,  X0  ,   { VDD,VSS}    );
DG_SE2DIFF_1X2 #( .circuit( "async" ) )  S2 (  CLK  ,  ENBL  ,  CP  ,  CN  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  X4 (  A1  ,  B1  ,  X1  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  X5 (  A2  ,  A2  ,  X2  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  X6 (  A3  ,  B3  ,  X3  ,   { VDD,VSS}    );
DG_OR4_4X1  X7 (  X0  ,  X1  ,  X2  ,  X3  ,  ENBL  ,   { VDD,VSS}    );
endmodule