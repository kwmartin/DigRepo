`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_CNTR8D.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_CNTR8D.sym

module KM_CNTR8D #(
  parameter circuit = "subcirc"
)
(
  input wire [7:0] D,
  input wire INIT,
  input wire CLK,
  output wire LD,
  output wire [7:0] QN,
  output wire [7:0] QP,
  input wire VDD,VSS
);
wire LD_N ;
wire CN ;
wire CP ;
wire COUT0 ;
wire COUT1 ;

KM_CNTR4E  CNTR0 (  LD  ,  D[3:0]   ,  VDD  ,  INIT  ,   CP, CN    ,  QP[3:0]   ,  QN[3:0]   ,  COUT0  ,   { VDD,VSS}    );
KM_CNTR4E  CNTR1 (  LD  ,  D[7:4]   ,  COUT0  ,  INIT  ,   CP, CN    ,  QP[7:4]   ,  QN[7:4]   ,  COUT1  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  NAND1 (  COUT0  ,  COUT1  ,  LD_N  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV1 (  LD_N  ,  LD  ,   { VDD,VSS}    );
DG_SNGL2DIFF_1X2 #( .circuit( "async" ) )  S2D2 (  CLK  ,  CP  ,  CN  ,   { VDD,VSS}    );
endmodule