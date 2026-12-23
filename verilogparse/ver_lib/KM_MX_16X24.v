`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_MX_16X24.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_MX_16X24.sym

module KM_MX_16X24
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [3:0] SL,
  input wire [23:0] D15_,
  input wire [23:0] D14_,
  input wire [23:0] D13_,
  input wire [23:0] D12_,
  input wire [23:0] D11_,
  input wire [23:0] D10_,
  input wire [23:0] D9_,
  input wire [23:0] D8_,
  input wire [23:0] D7_,
  input wire [23:0] D6_,
  input wire [23:0] D5_,
  input wire [23:0] D4_,
  input wire [23:0] D3_,
  input wire [23:0] D2_,
  input wire [23:0] D1_,
  input wire [23:0] D0_,
  output wire [23:0] O,
  input wire VDD,VSS
);
wire [3:0] SLCT ;

KM_MX_16X1B #( .circuit( "async" ) )  MX0 (  SLCT[3:0]   ,   { D15_[0],D14_[0],D13_[0],D12_[0],D11_[0],D10_[0],D9_[0],D8_[0],D7_[0],D6_[0],D5_[0],D4_[0],D3_[0],D2_[0],D1_[0],D0_[0]}    ,  O[0]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX1 (  SLCT[3:0]   ,   { D15_[1],D14_[1],D13_[1],D12_[1],D11_[1],D10_[1],D9_[1],D8_[1],D7_[1],D6_[1],D5_[1],D4_[1],D3_[1],D2_[1],D1_[1],D0_[1]}    ,  O[1]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX2 (  SLCT[3:0]   ,   { D15_[2],D14_[2],D13_[2],D12_[2],D11_[2],D10_[2],D9_[2],D8_[2],D7_[2],D6_[2],D5_[2],D4_[2],D3_[2],D2_[2],D1_[2],D0_[2]}    ,  O[2]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX3 (  SLCT[3:0]   ,   { D15_[3],D14_[3],D13_[3],D12_[3],D11_[3],D10_[3],D9_[3],D8_[3],D7_[3],D6_[3],D5_[3],D4_[3],D3_[3],D2_[3],D1_[3],D0_[3]}    ,  O[3]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX4 (  SLCT[3:0]   ,   { D15_[4],D14_[4],D13_[4],D12_[4],D11_[4],D10_[4],D9_[4],D8_[4],D7_[4],D6_[4],D5_[4],D4_[4],D3_[4],D2_[4],D1_[4],D0_[4]}    ,  O[4]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX5 (  SLCT[3:0]   ,   { D15_[5],D14_[5],D13_[5],D12_[5],D11_[5],D10_[5],D9_[5],D8_[5],D7_[5],D6_[5],D5_[5],D4_[5],D3_[5],D2_[5],D1_[5],D0_[5]}    ,  O[5]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX7 (  SLCT[3:0]   ,   { D15_[7],D14_[7],D13_[7],D12_[7],D11_[7],D10_[7],D9_[7],D8_[7],D7_[7],D6_[7],D5_[7],D4_[7],D3_[7],D2_[7],D1_[7],D0_[7]}    ,  O[7]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX6 (  SLCT[3:0]   ,   { D15_[6],D14_[6],D13_[6],D12_[6],D11_[6],D10_[6],D9_[6],D8_[6],D7_[6],D6_[6],D5_[6],D4_[6],D3_[6],D2_[6],D1_[6],D0_[6]}    ,  O[6]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX8 (  SLCT[3:0]   ,   { D15_[8],D14_[8],D13_[8],D12_[8],D11_[8],D10_[8],D9_[8],D8_[8],D7_[8],D6_[8],D5_[8],D4_[8],D3_[8],D2_[8],D1_[8],D0_[8]}    ,  O[8]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX9 (  SLCT[3:0]   ,   { D15_[9],D14_[9],D13_[9],D12_[9],D11_[9],D10_[9],D9_[9],D8_[9],D7_[9],D6_[9],D5_[9],D4_[9],D3_[9],D2_[9],D1_[9],D0_[9]}    ,  O[9]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX11 (  SLCT[3:0]   ,   { D15_[11],D14_[11],D13_[11],D12_[11],D11_[11],D10_[11],D9_[11],D8_[11],D7_[11],D6_[11],D5_[11],D4_[11],D3_[11],D2_[11],D1_[11],D0_[11]}    ,  O[11]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX10 (  SLCT[3:0]   ,   { D15_[10],D14_[10],D13_[10],D12_[10],D11_[10],D10_[10],D9_[10],D8_[10],D7_[10],D6_[10],D5_[10],D4_[10],D3_[10],D2_[10],D1_[10],D0_[10]}    ,  O[10]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX14 (  SLCT[3:0]   ,   { D15_[14],D14_[14],D13_[14],D12_[14],D11_[14],D10_[14],D9_[14],D8_[14],D7_[14],D6_[14],D5_[14],D4_[14],D3_[14],D2_[14],D1_[14],D0_[14]}    ,  O[14]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX15 (  SLCT[3:0]   ,   { D15_[15],D14_[15],D13_[15],D12_[15],D11_[15],D10_[15],D9_[15],D8_[15],D7_[15],D6_[15],D5_[15],D4_[15],D3_[15],D2_[15],D1_[15],D0_[15]}    ,  O[15]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX13 (  SLCT[3:0]   ,   { D15_[13],D14_[13],D13_[13],D12_[13],D11_[13],D10_[13],D9_[13],D8_[13],D7_[13],D6_[13],D5_[13],D4_[13],D3_[13],D2_[13],D1_[13],D0_[13]}    ,  O[13]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX12 (  SLCT[3:0]   ,   { D15_[12],D14_[12],D13_[12],D12_[12],D11_[12],D10_[12],D9_[12],D8_[12],D7_[12],D6_[12],D5_[12],D4_[12],D3_[12],D2_[12],D1_[12],D0_[12]}    ,  O[12]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX16 (  SLCT[3:0]   ,   { D15_[16],D14_[16],D13_[16],D12_[16],D11_[16],D10_[16],D9_[16],D8_[16],D7_[16],D6_[16],D5_[16],D4_[16],D3_[16],D2_[16],D1_[16],D0_[16]}    ,  O[16]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX17 (  SLCT[3:0]   ,   { D15_[17],D14_[17],D13_[17],D12_[17],D11_[17],D10_[17],D9_[17],D8_[17],D7_[17],D6_[17],D5_[17],D4_[17],D3_[17],D2_[17],D1_[17],D0_[17]}    ,  O[17]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX19 (  SLCT[3:0]   ,   { D15_[19],D14_[19],D13_[19],D12_[19],D11_[19],D10_[19],D9_[19],D8_[19],D7_[19],D6_[19],D5_[19],D4_[19],D3_[19],D2_[19],D1_[19],D0_[19]}    ,  O[19]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX18 (  SLCT[3:0]   ,   { D15_[18],D14_[18],D13_[18],D12_[18],D11_[18],D10_[18],D9_[18],D8_[18],D7_[18],D6_[18],D5_[18],D4_[18],D3_[18],D2_[18],D1_[18],D0_[18]}    ,  O[18]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX22 (  SLCT[3:0]   ,   { D15_[22],D14_[22],D13_[22],D12_[22],D11_[22],D10_[22],D9_[22],D8_[22],D7_[22],D6_[22],D5_[22],D4_[22],D3_[22],D2_[22],D1_[22],D0_[22]}    ,  O[22]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX23 (  SLCT[3:0]   ,   { D15_[23],D14_[23],D13_[23],D12_[23],D11_[23],D10_[23],D9_[23],D8_[23],D7_[23],D6_[23],D5_[23],D4_[23],D3_[23],D2_[23],D1_[23],D0_[23]}    ,  O[23]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX21 (  SLCT[3:0]   ,   { D15_[21],D14_[21],D13_[21],D12_[21],D11_[21],D10_[21],D9_[21],D8_[21],D7_[21],D6_[21],D5_[21],D4_[21],D3_[21],D2_[21],D1_[21],D0_[21]}    ,  O[21]  ,   { VDD,VSS}    );
KM_MX_16X1B #( .circuit( "async" ) )  MX20 (  SLCT[3:0]   ,   { D15_[20],D14_[20],D13_[20],D12_[20],D11_[20],D10_[20],D9_[20],D8_[20],D7_[20],D6_[20],D5_[20],D4_[20],D3_[20],D2_[20],D1_[20],D0_[20]}    ,  O[20]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_3 (  SL[3]  ,  SLCT[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_2 (  SL[2]  ,  SLCT[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_1 (  SL[1]  ,  SLCT[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0 (  SL[0]  ,  SLCT[0]  ,   { VDD,VSS}    );
endmodule