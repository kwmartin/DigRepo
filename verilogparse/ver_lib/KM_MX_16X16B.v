`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_MX_16X16B.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_MX_16X16B.sym

module KM_MX_16X16B
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [3:0] S,
  input wire [15:0] D15_,
  input wire [15:0] D14_,
  input wire [15:0] D13_,
  input wire [15:0] D12_,
  input wire [15:0] D11_,
  input wire [15:0] D10_,
  input wire [15:0] D9_,
  input wire [15:0] D8_,
  input wire [15:0] D7_,
  input wire [15:0] D6_,
  input wire [15:0] D5_,
  input wire [15:0] D4_,
  input wire [15:0] D3_,
  input wire [15:0] D2_,
  input wire [15:0] D1_,
  input wire [15:0] D0_,
  output wire [15:0] OUT,
  input wire VDD,VSS
);
wire [3:0] SA ;
wire [15:0] O ;
wire [3:0] SB ;
wire [3:0] SA_ ;
wire [3:0] SB_ ;

KM_MX_16X1C #( .circuit( "async" ) )  MX_7 (  SA[3:0]   ,  SB[3:0]   ,   { D15_[7],D14_[7],D13_[7],D12_[7],D11_[7],D10_[7],D9_[7],D8_[7],D7_[7],D6_[7],D5_[7],D4_[7],D3_[7],D2_[7],D1_[7],D0_[7]}    ,  O[7]  ,   { VDD,VSS}    );
KM_DEC_2X4 #( .circuit( "async" ) )  DECA1 (  S[1:0]   ,  SA_[3:0]   ,   { VDD,VSS}    );
KM_DEC_2X4 #( .circuit( "async" ) )  DECB1 (  S[3:2]   ,  SB_[3:0]   ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  X1_3 (  SA_[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  X1_2 (  SA_[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  X1_1 (  SA_[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  X1_0 (  SA_[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  X2_3 (  SB_[3]  ,  SB[3]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  X2_2 (  SB_[2]  ,  SB[2]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  X2_1 (  SB_[1]  ,  SB[1]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  X2_0 (  SB_[0]  ,  SB[0]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BF_7 (  O[7]  ,  OUT[7]  ,   { VDD,VSS}    );
KM_MX_16X1C #( .circuit( "async" ) )  MX_6 (  SA[3:0]   ,  SB[3:0]   ,   { D15_[6],D14_[6],D13_[6],D12_[6],D11_[6],D10_[6],D9_[6],D8_[6],D7_[6],D6_[6],D5_[6],D4_[6],D3_[6],D2_[6],D1_[6],D0_[6]}    ,  O[6]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BF_6 (  O[6]  ,  OUT[6]  ,   { VDD,VSS}    );
KM_MX_16X1C #( .circuit( "async" ) )  MX_5 (  SA[3:0]   ,  SB[3:0]   ,   { D15_[5],D14_[5],D13_[5],D12_[5],D11_[5],D10_[5],D9_[5],D8_[5],D7_[5],D6_[5],D5_[5],D4_[5],D3_[5],D2_[5],D1_[5],D0_[5]}    ,  O[5]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BF_5 (  O[5]  ,  OUT[5]  ,   { VDD,VSS}    );
KM_MX_16X1C #( .circuit( "async" ) )  MX_4 (  SA[3:0]   ,  SB[3:0]   ,   { D15_[4],D14_[4],D13_[4],D12_[4],D11_[4],D10_[4],D9_[4],D8_[4],D7_[4],D6_[4],D5_[4],D4_[4],D3_[4],D2_[4],D1_[4],D0_[4]}    ,  O[4]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BF_4 (  O[4]  ,  OUT[4]  ,   { VDD,VSS}    );
KM_MX_16X1C #( .circuit( "async" ) )  MX_3 (  SA[3:0]   ,  SB[3:0]   ,   { D15_[3],D14_[3],D13_[3],D12_[3],D11_[3],D10_[3],D9_[3],D8_[3],D7_[3],D6_[3],D5_[3],D4_[3],D3_[3],D2_[3],D1_[3],D0_[3]}    ,  O[3]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BF_3 (  O[3]  ,  OUT[3]  ,   { VDD,VSS}    );
KM_MX_16X1C #( .circuit( "async" ) )  MX_2 (  SA[3:0]   ,  SB[3:0]   ,   { D15_[2],D14_[2],D13_[2],D12_[2],D11_[2],D10_[2],D9_[2],D8_[2],D7_[2],D6_[2],D5_[2],D4_[2],D3_[2],D2_[2],D1_[2],D0_[2]}    ,  O[2]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BF_2 (  O[2]  ,  OUT[2]  ,   { VDD,VSS}    );
KM_MX_16X1C #( .circuit( "async" ) )  MX_1 (  SA[3:0]   ,  SB[3:0]   ,   { D15_[1],D14_[1],D13_[1],D12_[1],D11_[1],D10_[1],D9_[1],D8_[1],D7_[1],D6_[1],D5_[1],D4_[1],D3_[1],D2_[1],D1_[1],D0_[1]}    ,  O[1]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BF_1 (  O[1]  ,  OUT[1]  ,   { VDD,VSS}    );
KM_MX_16X1C #( .circuit( "async" ) )  MX_0 (  SA[3:0]   ,  SB[3:0]   ,   { D15_[0],D14_[0],D13_[0],D12_[0],D11_[0],D10_[0],D9_[0],D8_[0],D7_[0],D6_[0],D5_[0],D4_[0],D3_[0],D2_[0],D1_[0],D0_[0]}    ,  O[0]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BF_0 (  O[0]  ,  OUT[0]  ,   { VDD,VSS}    );
KM_MX_16X1C #( .circuit( "async" ) )  MX_15 (  SA[3:0]   ,  SB[3:0]   ,   { D15_[15],D14_[15],D13_[15],D12_[15],D11_[15],D10_[15],D9_[15],D8_[15],D7_[15],D6_[15],D5_[15],D4_[15],D3_[15],D2_[15],D1_[15],D0_[15]}    ,  O[15]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BF_15 (  O[15]  ,  OUT[15]  ,   { VDD,VSS}    );
KM_MX_16X1C #( .circuit( "async" ) )  MX_14 (  SA[3:0]   ,  SB[3:0]   ,   { D15_[14],D14_[14],D13_[14],D12_[14],D11_[14],D10_[14],D9_[14],D8_[14],D7_[14],D6_[14],D5_[14],D4_[14],D3_[14],D2_[14],D1_[14],D0_[14]}    ,  O[14]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BF_14 (  O[14]  ,  OUT[14]  ,   { VDD,VSS}    );
KM_MX_16X1C #( .circuit( "async" ) )  MX_13 (  SA[3:0]   ,  SB[3:0]   ,   { D15_[13],D14_[13],D13_[13],D12_[13],D11_[13],D10_[13],D9_[13],D8_[13],D7_[13],D6_[13],D5_[13],D4_[13],D3_[13],D2_[13],D1_[13],D0_[13]}    ,  O[13]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BF_13 (  O[13]  ,  OUT[13]  ,   { VDD,VSS}    );
KM_MX_16X1C #( .circuit( "async" ) )  MX_12 (  SA[3:0]   ,  SB[3:0]   ,   { D15_[12],D14_[12],D13_[12],D12_[12],D11_[12],D10_[12],D9_[12],D8_[12],D7_[12],D6_[12],D5_[12],D4_[12],D3_[12],D2_[12],D1_[12],D0_[12]}    ,  O[12]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BF_12 (  O[12]  ,  OUT[12]  ,   { VDD,VSS}    );
KM_MX_16X1C #( .circuit( "async" ) )  MX_11 (  SA[3:0]   ,  SB[3:0]   ,   { D15_[11],D14_[11],D13_[11],D12_[11],D11_[11],D10_[11],D9_[11],D8_[11],D7_[11],D6_[11],D5_[11],D4_[11],D3_[11],D2_[11],D1_[11],D0_[11]}    ,  O[11]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BF_11 (  O[11]  ,  OUT[11]  ,   { VDD,VSS}    );
KM_MX_16X1C #( .circuit( "async" ) )  MX_10 (  SA[3:0]   ,  SB[3:0]   ,   { D15_[10],D14_[10],D13_[10],D12_[10],D11_[10],D10_[10],D9_[10],D8_[10],D7_[10],D6_[10],D5_[10],D4_[10],D3_[10],D2_[10],D1_[10],D0_[10]}    ,  O[10]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BF_10 (  O[10]  ,  OUT[10]  ,   { VDD,VSS}    );
KM_MX_16X1C #( .circuit( "async" ) )  MX_9 (  SA[3:0]   ,  SB[3:0]   ,   { D15_[9],D14_[9],D13_[9],D12_[9],D11_[9],D10_[9],D9_[9],D8_[9],D7_[9],D6_[9],D5_[9],D4_[9],D3_[9],D2_[9],D1_[9],D0_[9]}    ,  O[9]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BF_9 (  O[9]  ,  OUT[9]  ,   { VDD,VSS}    );
KM_MX_16X1C #( .circuit( "async" ) )  MX_8 (  SA[3:0]   ,  SB[3:0]   ,   { D15_[8],D14_[8],D13_[8],D12_[8],D11_[8],D10_[8],D9_[8],D8_[8],D7_[8],D6_[8],D5_[8],D4_[8],D3_[8],D2_[8],D1_[8],D0_[8]}    ,  O[8]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BF_8 (  O[8]  ,  OUT[8]  ,   { VDD,VSS}    );
endmodule