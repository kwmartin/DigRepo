`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CMPLX_FLTR3C.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_CMPLX_FLTR3C.sym

module TST_CMPLX_FLTR3C
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire INITK,
  input wire [19:0] RCOEF,
  input wire [19:0] QCOEF,
  input wire [19:0] XR,
  input wire [19:0] XQ,
  input wire [17:0] RG0,
  input wire INIT,
  input wire CLK,
  output wire [19:0] X3R,
  output wire [19:0] X3Q,
  output wire CSCR,
  input wire VDD,VSS
);
wire [19:0] X0Q ;
wire CLKB ;
wire [19:0] X2Q ;
wire P0R ;
wire [19:0] D_X3R ;
wire [19:0] D_RL ;
wire [19:0] D_X2Q ;
wire [19:0] X2R ;
wire [19:0] X0R ;
wire [19:0] D_X3Q ;
wire [19:0] D_X1Q ;
wire [19:0] D_X1R ;
wire [17:0] ADDR0R_ ;
wire [17:0] RLN_ ;
wire [19:0] D_X0Q ;
wire [19:0] X1Q ;
wire [17:0] RL_ ;
wire Z ;
wire C0R ;
wire CSCRN ;
wire [19:0] D_X2R ;
wire [19:0] X1R ;
wire G0R ;
wire [19:0] D_X0R ;

DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
CMPLX_FLTR3 #( .circuit( "sync" ) )  FLTR (  XR[19:0]   ,  XQ[19:0]   ,  RCOEF[19:0]   ,  QCOEF[19:0]   ,  INITK  ,  INIT  ,  CLKB  ,  X0R[19:0]   ,  X0Q[19:0]   ,  X1R[19:0]   ,  X1Q[19:0]   ,  X2R[19:0]   ,  X2Q[19:0]   ,  X3R[19:0]   ,  X3Q[19:0]   ,   { VDD,VSS}    );
CLA18 #( .circuit( "async" ) )  ADDR0R (  RG0[17:0]   ,  RL_[17:0]   ,  Z  ,  C0R  ,  G0R  ,  P0R  ,  ADDR0R_[17:0]   ,   { VDD,VSS}    );
KM_REGS18 #( .circuit( "sync" ) )  REG0R (  CLKB  ,  INIT  ,  ADDR0R_[17:0]   ,  RLN_[17:0]   ,  RL_[17:0]   ,   { VDD,VSS}    );
KM_SCRMBLR #( .circuit( "subcirc" ) )  SCRMBL (  C0R  ,  INIT  ,  CLKB  ,   CSCR, CSCRN    ,   { VDD,VSS}    );
OUT_BUS20 #( .FILENAME( "TST_CMPLX_FLTR3C_X0R.dat" ) )  DAT_X0R (  X0R[19:0]   ,  D_X0R[19:0]   ,  CLKB  ,   { VDD,VSS}    );
OUT_BUS20 #( .FILENAME( "TST_CMPLX_FLTR3C_X0Q.dat" ) )  DAT_X0Q (  X0Q[19:0]   ,  D_X0Q[19:0]   ,  CLKB  ,   { VDD,VSS}    );
OUT_BUS20 #( .FILENAME( "TST_CMPLX_FLTR3C_X1R.dat" ) )  DAT_X1R (  X1R[19:0]   ,  D_X1R[19:0]   ,  CLKB  ,   { VDD,VSS}    );
OUT_BUS20 #( .FILENAME( "TST_CMPLX_FLTR3C_X1Q.dat" ) )  DAT_X1Q (  X1Q[19:0]   ,  D_X1Q[19:0]   ,  CLKB  ,   { VDD,VSS}    );
OUT_BUS20 #( .FILENAME( "TST_CMPLX_FLTR3C_X2R.dat" ) )  DAT_X2R (  X2R[19:0]   ,  D_X2R[19:0]   ,  CLKB  ,   { VDD,VSS}    );
OUT_BUS20 #( .FILENAME( "TST_CMPLX_FLTR3C_X2Q.dat" ) )  DAT_X2Q (  X2Q[19:0]   ,  D_X2Q[19:0]   ,  CLKB  ,   { VDD,VSS}    );
OUT_BUS20 #( .FILENAME( "TST_CMPLX_FLTR3C_X3R.dat" ) )  DAT_X3R (  X3R[19:0]   ,  D_X3R[19:0]   ,  CLKB  ,   { VDD,VSS}    );
OUT_BUS20 #( .FILENAME( "TST_CMPLX_FLTR3C_X3Q.dat" ) )  DAT_X3Q (  X3Q[19:0]   ,  D_X3Q[19:0]   ,  CLKB  ,   { VDD,VSS}    );
OUT_BUS20 #( .FILENAME( "TST_CMPLX_FLTR3C_RL.dat" ) )  DAT_RL (   { Z,Z,RL_[17],RL_[16],RL_[15],RL_[14],RL_[13],RL_[12],RL_[11],RL_[10],RL_[9],RL_[8],RL_[7],RL_[6],RL_[5],RL_[4],RL_[3],RL_[2],RL_[1],RL_[0]}    ,  D_RL[19:0]   ,  CLKB  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
endmodule