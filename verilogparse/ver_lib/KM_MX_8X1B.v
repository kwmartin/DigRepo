`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_MX_8X1B.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_MX_8X1B.sym

module KM_MX_8X1B
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [2:0] S,
  input wire [7:0] D,
  output wire OUT,
  input wire VDD,VSS
);
wire [3:0] SA_ ;
wire [1:0] DA ;
wire [1:0] SB_ ;

KM_DEC_2X4 #( .circuit( "async" ) )  DECA (  S[1:0]   ,  SA_[3:0]   ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MX1 (  SA_[3:0]   ,  D[7:4]   ,  DA[1]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MX0 (  SA_[3:0]   ,  D[3:0]   ,  DA[0]  ,   { VDD,VSS}    );
DG_MX_2X1 #( .circuit( "async" ) )  MX_OUT1 (  SB_[1:0]   ,  DA[1:0]   ,  OUT  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  X1 (  S[2]  ,  SB_[0]  ,   { VDD,VSS}    );
DG_BUF2_1X1 #( .circuit( "async" ) )  X2 (  S[2]  ,  SB_[1]  ,   { VDD,VSS}    );
endmodule