`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_MX_16X1C.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_MX_16X1C.sym

module KM_MX_16X1C
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [3:0] SA,
  input wire [3:0] SB,
  input wire [15:0] D,
  output wire OUT,
  input wire VDD,VSS
);
wire [3:0] DA ;

DG_MX_4X1 #( .circuit( "async" ) )  MX3 (  SA[3:0]   ,  D[15:12]   ,  DA[3]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MX2 (  SA[3:0]   ,  D[11:8]   ,  DA[2]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MX1 (  SA[3:0]   ,  D[7:4]   ,  DA[1]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MX0 (  SA[3:0]   ,  D[3:0]   ,  DA[0]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MX_OUT (  SB[3:0]   ,  DA[3:0]   ,  OUT  ,   { VDD,VSS}    );
endmodule