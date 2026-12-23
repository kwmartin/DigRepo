`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_MX_16X16B.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_MX_16X16B.sym

module TST_MX_16X16B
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
  input wire VDDA,VSSA
);
KM_MX_16X16B #( .circuit( "async" ) )  X1 (  S[3:0]   ,  D15_[15:0]   ,  D14_[15:0]   ,  D13_[15:0]   ,  D12_[15:0]   ,  D11_[15:0]   ,  D10_[15:0]   ,  D9_[15:0]   ,  D8_[15:0]   ,  D7_[15:0]   ,  D6_[15:0]   ,  D5_[15:0]   ,  D4_[15:0]   ,  D3_[15:0]   ,  D2_[15:0]   ,  D1_[15:0]   ,  D0_[15:0]   ,  OUT[15:0]   ,   VDDA, VSSA    );
endmodule