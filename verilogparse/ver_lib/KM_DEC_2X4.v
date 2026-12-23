`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_DEC_2X4.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_DEC_2X4.sym

module KM_DEC_2X4
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [1:0] D,
  output wire [3:0] S,
  input wire VDD,VSS
);
wire D0_M ;
wire D1_M ;

DG_INV2_1X1 #( .circuit( "async" ) )  INV_1 (  D[1]  ,  D1_M  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_2 (  D[0]  ,  D0_M  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND_3 (  D0_M  ,  D1_M  ,  S[0]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND_4 (  D[0]  ,  D1_M  ,  S[1]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND_5 (  D0_M  ,  D[1]  ,  S[2]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND_6 (  D[0]  ,  D[1]  ,  S[3]  ,   { VDD,VSS}    );
DG_DMMY #( .circuit( "async" ) )  DMY_0 (   { VDD,VSS}    );
DG_DMMY #( .circuit( "async" ) )  DMY_1 (   { VDD,VSS}    );
DG_DMMY #( .circuit( "async" ) )  DMY_6 (   { VDD,VSS}    );
DG_DMMY #( .circuit( "async" ) )  DMY_7 (   { VDD,VSS}    );
endmodule