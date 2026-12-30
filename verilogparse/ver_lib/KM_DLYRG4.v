`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_DLYRG4.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_DLYRG4.sym

module KM_DLYRG4
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [3:0] D,
  input wire INIT,
  input wire CLK,
  output wire [3:0] OUT,
  input wire VDD,VSS
);
wire [3:0] DLY4_ ;
wire [3:0] DLY2_ ;
wire [3:0] DLY3_ ;
wire [3:0] DLY1_ ;

KM_RG4B #( .circuit( "sync" ) )  REG1 (  D[3:0]   ,  INIT  ,  CLK  ,  DLY1_[3:0]   ,   { VDD,VSS}    );
KM_RG4B #( .circuit( "sync" ) )  REG2 (  DLY1_[3:0]   ,  INIT  ,  CLK  ,  DLY2_[3:0]   ,   { VDD,VSS}    );
KM_RG4B #( .circuit( "sync" ) )  REG3 (  DLY2_[3:0]   ,  INIT  ,  CLK  ,  DLY3_[3:0]   ,   { VDD,VSS}    );
KM_RG4B #( .circuit( "sync" ) )  REG4 (  DLY3_[3:0]   ,  INIT  ,  CLK  ,  DLY4_[3:0]   ,   { VDD,VSS}    );
KM_RG4B #( .circuit( "sync" ) )  REG5 (  DLY4_[3:0]   ,  INIT  ,  CLK  ,  OUT[3:0]   ,   { VDD,VSS}    );
endmodule