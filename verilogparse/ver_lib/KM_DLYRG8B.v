`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_DLYRG8B.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_DLYRG8B.sym

module KM_DLYRG8B
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [7:0] D,
  input wire INIT,
  input wire CLK,
  output wire [7:0] OUT,
  input wire VDD,VSS
);
wire [7:0] DLY1_ ;

KM_RG8B  REG1 (  D[7:0]   ,  INIT  ,  CLK  ,  DLY1_[7:0]   ,   { VDD,VSS}    );
KM_RG8B  REG2 (  DLY1_[7:0]   ,  INIT  ,  CLK  ,  OUT[7:0]   ,   { VDD,VSS}    );
endmodule