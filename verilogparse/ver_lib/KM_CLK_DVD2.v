`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_CLK_DVD2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_CLK_DVD2.sym

module KM_CLK_DVD2
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [1:0] DV,
  input wire [0:3] PH,
  output wire Q_P,Q_N,
  output wire R_P,R_N,
  input wire VDD,VSS
);
wire [2:0] SP ;
wire [3:0] RN ;
wire [3:0] RP ;
wire A1N ;
wire A1P ;
wire A2N ;
wire A2P ;
wire B1N ;
wire B1P ;
wire B2N ;
wire B2P ;
wire PHB0 ;
wire PHB1 ;
wire PHB2 ;
wire PHB3 ;
wire [2:0] SN ;
wire MXQN ;
wire MXQP ;
wire MXRN ;
wire MXRP ;
wire L0N ;
wire L0P ;
wire L1N ;
wire L1P ;
wire L2N ;
wire L2P ;
wire L3N ;
wire L3P ;
wire L4N ;
wire L4P ;
wire L5N ;
wire L5P ;

KM_MX_DIFF #( .circuit( "async" ) )  MX3B (   SP[0], SN[0]    ,   B2P, B2N    ,   PH[1], PH[3]    ,   MXQP, MXQN    ,   { VDD,VSS}    );
KM_MX_DIFF #( .circuit( "async" ) )  MX3A (   SP[0], SN[0]    ,   A2P, A2N    ,   PH[0], PH[2]    ,   MXRP, MXRN    ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_2 (  SP[2]  ,  SN[2]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_1 (  SP[1]  ,  SN[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_0 (  SP[0]  ,  SN[0]  ,   { VDD,VSS}    );
KM_DCDR #( .circuit( "async" ) )  DCDR1 (  DV[1:0]   ,  SP[2:0]   ,   { VDD,VSS}    );
KM_MX_DIFF #( .circuit( "async" ) )  MX2B (   SP[1], SN[1]    ,   B1P, B1N    ,   L1P, L1N    ,   B2P, B2N    ,   { VDD,VSS}    );
KM_MX_DIFF #( .circuit( "async" ) )  MX2A (   SP[1], SN[1]    ,   A1P, A1N    ,   L0P, L0N    ,   A2P, A2N    ,   { VDD,VSS}    );
KM_MX_DIFF #( .circuit( "async" ) )  MX1B (   SP[2], SN[2]    ,   VSS, VDD    ,   L5P, L5N    ,   B1P, B1N    ,   { VDD,VSS}    );
KM_MX_DIFF #( .circuit( "async" ) )  MX1A (   SP[2], SN[2]    ,   VSS, VDD    ,   L3P, L3N    ,   A1P, A1N    ,   { VDD,VSS}    );
DG_LR6X2_DIFF #( .circuit( "sync" ) )  L0 (   L1N, L1P    ,   RN[1], RP[1]    ,   PHB0, PHB2    ,   L0P, L0N    ,   { VDD,VSS}    );
DG_LR6X2_DIFF #( .circuit( "sync" ) )  L1 (   L0P, L0N    ,   RN[1], RP[1]    ,   PHB2, PHB0    ,   L1P, L1N    ,   { VDD,VSS}    );
DG_LR6X2_DIFF #( .circuit( "sync" ) )  L2 (   L5N, L5P    ,   RN[2], RP[2]    ,   PHB0, PHB2    ,   L2P, L2N    ,   { VDD,VSS}    );
DG_LR6X2_DIFF #( .circuit( "sync" ) )  L3 (   L2P, L2N    ,   RN[2], RP[2]    ,   PHB2, PHB0    ,   L3P, L3N    ,   { VDD,VSS}    );
DG_LR6X2_DIFF #( .circuit( "sync" ) )  L4 (   L3P, L3N    ,   RN[2], RP[2]    ,   PHB0, PHB2    ,   L4P, L4N    ,   { VDD,VSS}    );
DG_LR6X2_DIFF #( .circuit( "sync" ) )  L5 (   L4P, L4N    ,   RN[2], RP[2]    ,   PHB2, PHB0    ,   L5P, L5N    ,   { VDD,VSS}    );
KM_DEC_2X4 #( .circuit( "async" ) )  DEC2 (  DV[1:0]   ,  RP[3:0]   ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_2_3 (  RP[3]  ,  RN[3]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_2_2 (  RP[2]  ,  RN[2]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_2_1 (  RP[1]  ,  RN[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_2_0 (  RP[0]  ,  RN[0]  ,   { VDD,VSS}    );
DG_DIFF_BFR #( .circuit( "async" ) )  BFR4 (   MXRP, MXRN    ,   R_P, R_N    ,   { VDD,VSS}    );
DG_DIFF_BFR #( .circuit( "async" ) )  BUF_1 (   MXQP, MXQN    ,   Q_P, Q_N    ,   { VDD,VSS}    );
DG_DIFF_BFR #( .circuit( "async" ) )  BFR0 (   PH[0], PH[2]    ,   PHB0, PHB2    ,   { VDD,VSS}    );
DG_DIFF_BFR #( .circuit( "async" ) )  BFR1 (   PH[1], PH[3]    ,   PHB1, PHB3    ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "4F" ) )  C_2 (  VSS  ,  MXRN  );
CAP #( .circuit( "async" ), .value( "4F" ) )  C_3 (  VSS  ,  MXRP  );
CAP #( .circuit( "async" ), .value( "4F" ) )  C_4 (  VSS  ,  A2P  );
CAP #( .circuit( "async" ), .value( "4F" ) )  C_5 (  VSS  ,  A2N  );
CAP #( .circuit( "async" ), .value( "6F" ) )  C_6 (  VSS  ,  L3N  );
CAP #( .circuit( "async" ), .value( "6F" ) )  C_7 (  VSS  ,  L3P  );
CAP #( .circuit( "async" ), .value( "6F" ) )  C_8 (  VSS  ,  L2P  );
CAP #( .circuit( "async" ), .value( "6F" ) )  C_9 (  VSS  ,  L2N  );
CAP #( .circuit( "async" ), .value( "6F" ) )  C_10 (  VSS  ,  L4N  );
CAP #( .circuit( "async" ), .value( "6F" ) )  C_11 (  VSS  ,  L4P  );
CAP #( .circuit( "async" ), .value( "6F" ) )  C_12 (  VSS  ,  L5P  );
CAP #( .circuit( "async" ), .value( "6F" ) )  CL5P (  VSS  ,  L5N  );
CAP #( .circuit( "async" ), .value( "6F" ) )  C_13 (  VSS  ,  L0N  );
CAP #( .circuit( "async" ), .value( "6F" ) )  C_14 (  VSS  ,  L0P  );
CAP #( .circuit( "async" ), .value( "6F" ) )  C_15 (  VSS  ,  L1P  );
CAP #( .circuit( "async" ), .value( "6F" ) )  C_16 (  VSS  ,  L1N  );
CAP #( .circuit( "async" ), .value( "4F" ) )  C_17 (  VSS  ,  B2N  );
CAP #( .circuit( "async" ), .value( "4F" ) )  C_18 (  VSS  ,  B2P  );
CAP #( .circuit( "async" ), .value( "4F" ) )  C_19 (  VSS  ,  MXQP  );
CAP #( .circuit( "async" ), .value( "4F" ) )  C_20 (  VSS  ,  MXQN  );
endmodule