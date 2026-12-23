`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CNTR8G.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CNTR8G.sym

module CNTR8G #(
  parameter circuit = "subcirc"
)
(
  input wire [7:0] D,
  input wire INIT,
  input wire CLK,
  output wire [7:0] QP,
  output wire [7:0] QN,
  input wire VDD,VSS
);
wire LD_N ;
wire CN ;
wire CP ;
wire LD ;
wire COUT0 ;
wire COUT1 ;

KM_CNTR4G  CNTR0 (  VDD  ,  COUT0  ,   CP, CN    ,  D[3:0]   ,  INIT  ,  LD  ,  QN[3:0]   ,  QP[3:0]   ,   { VDD,VSS}    );
CNTRE4 #( .circuit( "subcirc" ) )  CNTR1 (  COUT0  ,  COUT1  ,   CP, CN    ,  D[7:4]   ,  INIT  ,  LD  ,  QN[7:4]   ,  QP[7:4]   ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  NAND1 (  COUT0  ,  COUT1  ,  LD_N  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV1 (  LD_N  ,  LD  ,   { VDD,VSS}    );
DG_SNGL2DIFF_1X2 #( .circuit( "async" ) )  S2D2 (  CLK  ,  CP  ,  CN  ,   { VDD,VSS}    );
endmodule