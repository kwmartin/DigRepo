`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_TRNSFRM_QD.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_TRNSFRM_QD.sym

module KM_TRNSFRM_QD
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [19:0] RLI,
  input wire [19:0] QDI,
  input wire [1:0] QD,
  input wire INIT,
  input wire CLK,
  output wire [20:0] RLO,
  output wire [20:0] QDO,
  input wire VDD,VSS
);
wire RINV ;
wire [19:0] QD_ ;
wire [20:0] RLO_ ;
wire [20:0] QDO_ ;
wire [19:0] RL_ ;
wire SWAP ;
wire COQ ;
wire COR ;
wire N1152 ;
wire N1197 ;
wire QINV ;
wire N1206 ;

KM_2CMPL20 #( .circuit( "async" ) )  RLINV (  RINV  ,  RL_[19:0]   ,  RLO_[19:0]   ,  COR  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  EXOR_0 (  QD[1]  ,  QD[0]  ,  N1152  ,   { VDD,VSS}    );
KM_MX_2X20 #( .circuit( "async" ) )  RLSW (  SWAP  ,  RLI[19:0]   ,  QDI[19:0]   ,  RL_[19:0]   ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  BUF_1 (  N1152  ,  RINV  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  BUF_2 (  QD[1]  ,  QINV  ,   { VDD,VSS}    );
KM_MX_2X20 #( .circuit( "async" ) )  QDSW (  SWAP  ,  QDI[19:0]   ,  RLI[19:0]   ,  QD_[19:0]   ,   { VDD,VSS}    );
KM_2CMPL20 #( .circuit( "async" ) )  QDINV (  QINV  ,  QD_[19:0]   ,  QDO_[19:0]   ,  COQ  ,   { VDD,VSS}    );
KM_RG21 #( .circuit( "subcirc" ) )  REGR (  RLO_[20:0]   ,  INIT  ,  CLK  ,  RLO[20:0]   ,   { VDD,VSS}    );
KM_RG21 #( .circuit( "subcirc" ) )  REGQ (  QDO_[20:0]   ,  INIT  ,  CLK  ,  QDO[20:0]   ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  BUF_3 (  QD[0]  ,  SWAP  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR0 (  COR  ,  N1197  ,  RLO_[20]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_4 (  RINV  ,  N1197  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_5 (  QINV  ,  N1206  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR1 (  COQ  ,  N1206  ,  QDO_[20]  ,   { VDD,VSS}    );
endmodule