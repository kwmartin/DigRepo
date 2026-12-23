`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_MX_16X1B.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_MX_16X1B.sym

module KM_MX_16X1B
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [3:0] S,
  input wire [15:0] D,
  output wire OUT,
  input wire VDD,VSS
);
wire [3:0] SA_ ;
wire [3:0] DA ;
wire [3:0] SB_ ;

DG_MX_4X1 #( .circuit( "async" ) )  MX3 (  SA_[3:0]   ,  D[15:12]   ,  DA[3]  ,   { VDD,VSS}    );
KM_DEC_2X4 #( .circuit( "async" ) )  DECA (  S[1:0]   ,  SA_[3:0]   ,   { VDD,VSS}    );
KM_DEC_2X4 #( .circuit( "async" ) )  DECB (  S[3:2]   ,  SB_[3:0]   ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MX2 (  SA_[3:0]   ,  D[11:8]   ,  DA[2]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MX1 (  SA_[3:0]   ,  D[7:4]   ,  DA[1]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MX0 (  SA_[3:0]   ,  D[3:0]   ,  DA[0]  ,   { VDD,VSS}    );
DG_MX_4X1 #( .circuit( "async" ) )  MX_OUT (  SB_[3:0]   ,  DA[3:0]   ,  OUT  ,   { VDD,VSS}    );
endmodule