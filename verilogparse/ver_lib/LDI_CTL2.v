`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/LDI_CTL2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/LDI_CTL2.sym

module LDI_CTL2
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [19:0] K1,
  input wire [19:0] K2,
  input wire [3:0] CNT,
  input wire [1:0] RULE,
  input wire INIT,
  input wire CLK,
  output wire GO,
  input wire VDD,VSS
);
wire [1:0] CLKB ;
wire DONED ;
wire DONEN ;
wire MOV ;
wire OC0 ;
wire OC1 ;
wire CLOSE ;
wire R0N ;
wire [23:0] DM ;
wire RSG ;
wire [3:0] AC ;
wire DONE ;
wire EN ;
wire GC ;
wire GM ;
wire GR ;
wire [7:0] RCD ;
wire PC ;
wire PM ;
wire PR ;
wire WEB ;
wire [19:0] AR ;
wire WE ;
wire [23:0] DC ;
wire [19:0] K2N ;
wire MORE ;
wire MOVD ;
wire MOVN ;
wire [19:0] KREFN ;
wire H ;
wire Z ;
wire [11:0] KMN ;
wire CN3 ;
wire COC ;
wire COR ;
wire FREE ;
wire [7:0] RCN ;
wire TURN ;
wire [19:0] KRD ;
wire ENB ;
wire GOQN ;
wire [7:0] RC ;
wire [19:0] KREF ;
wire GOD ;
wire GON ;
wire [23:0] DR ;
wire HOLD ;
wire [2:0] INB ;
wire TURNN ;
wire HOLDN ;
wire LAST ;
wire INCP ;

DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0_1 (  CLK  ,  CLKB[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0_0 (  CLK  ,  CLKB[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFIN_2 (  INIT  ,  INB[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFIN_1 (  INIT  ,  INB[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFIN_0 (  INIT  ,  INB[0]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_0 (  Z  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TIHI_0 (  H  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVC (  CNT[3]  ,  CN3  ,   { VDD,VSS}    );
DG_AND2_4X1 #( .circuit( "async" ) )  AND_EN (  CNT[0]  ,  CNT[1]  ,  CNT[2]  ,  CN3  ,  EN  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFEN (  EN  ,  ENB  ,   { VDD,VSS}    );
KM_INC8 #( .circuit( "async" ) )  INC (  RC[7:0]   ,  ENB  ,  RCD[7:0]   ,  LAST  ,  INCP  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  RCNT_7 (  RCD[7]  ,  INB[2]  ,  Z  ,  CLKB[1]  ,  RC[7]  ,  RCN[7]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  RCNT_6 (  RCD[6]  ,  INB[2]  ,  Z  ,  CLKB[1]  ,  RC[6]  ,  RCN[6]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  RCNT_5 (  RCD[5]  ,  INB[2]  ,  Z  ,  CLKB[1]  ,  RC[5]  ,  RCN[5]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  RCNT_4 (  RCD[4]  ,  INB[2]  ,  Z  ,  CLKB[1]  ,  RC[4]  ,  RCN[4]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  RCNT_3 (  RCD[3]  ,  INB[1]  ,  Z  ,  CLKB[1]  ,  RC[3]  ,  RCN[3]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  RCNT_2 (  RCD[2]  ,  INB[1]  ,  Z  ,  CLKB[1]  ,  RC[2]  ,  RCN[2]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  RCNT_1 (  RCD[1]  ,  INB[1]  ,  Z  ,  CLKB[1]  ,  RC[1]  ,  RCN[1]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  RCNT_0 (  RCD[0]  ,  INB[1]  ,  Z  ,  CLKB[1]  ,  RC[0]  ,  RCN[0]  ,   { VDD,VSS}    );
DG_OR2_2X1 #( .circuit( "async" ) )  OR_D (  DONE  ,  LAST  ,  DONED  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  RDONE (  DONED  ,  INB[1]  ,  Z  ,  CLKB[1]  ,  DONE  ,  DONEN  ,   { VDD,VSS}    );
DG_AND2_4X1 #( .circuit( "async" ) )  AND_W (  ENB  ,  RC[0]  ,  RC[1]  ,  RC[2]  ,  WE  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFWE (  WE  ,  WEB  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_19 (  WEB  ,  KREF[19]  ,  K1[19]  ,  KRD[19]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_18 (  WEB  ,  KREF[18]  ,  K1[18]  ,  KRD[18]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_17 (  WEB  ,  KREF[17]  ,  K1[17]  ,  KRD[17]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_16 (  WEB  ,  KREF[16]  ,  K1[16]  ,  KRD[16]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_15 (  WEB  ,  KREF[15]  ,  K1[15]  ,  KRD[15]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_14 (  WEB  ,  KREF[14]  ,  K1[14]  ,  KRD[14]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_13 (  WEB  ,  KREF[13]  ,  K1[13]  ,  KRD[13]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_12 (  WEB  ,  KREF[12]  ,  K1[12]  ,  KRD[12]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_11 (  WEB  ,  KREF[11]  ,  K1[11]  ,  KRD[11]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_10 (  WEB  ,  KREF[10]  ,  K1[10]  ,  KRD[10]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_9 (  WEB  ,  KREF[9]  ,  K1[9]  ,  KRD[9]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_8 (  WEB  ,  KREF[8]  ,  K1[8]  ,  KRD[8]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_7 (  WEB  ,  KREF[7]  ,  K1[7]  ,  KRD[7]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_6 (  WEB  ,  KREF[6]  ,  K1[6]  ,  KRD[6]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_5 (  WEB  ,  KREF[5]  ,  K1[5]  ,  KRD[5]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_4 (  WEB  ,  KREF[4]  ,  K1[4]  ,  KRD[4]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_3 (  WEB  ,  KREF[3]  ,  K1[3]  ,  KRD[3]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_2 (  WEB  ,  KREF[2]  ,  K1[2]  ,  KRD[2]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_1 (  WEB  ,  KREF[1]  ,  K1[1]  ,  KRD[1]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXR_0 (  WEB  ,  KREF[0]  ,  K1[0]  ,  KRD[0]  ,   { VDD,VSS}    );
KM_REGS20 #( .circuit( "subcirc" ) )  RKR (  CLKB[0]  ,  INB[0]  ,  KRD[19:0]   ,  KREFN[19:0]   ,  KREF[19:0]   ,   { Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z}    ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CPAR (   { Z,Z,Z,Z,K1[19],K1[18],K1[17],K1[16],K1[15],K1[14],K1[13],K1[12],K1[11],K1[10],K1[9],K1[8],K1[7],K1[6],K1[5],K1[4],K1[3],K1[2],K1[1],K1[0]}    ,   { H,H,H,H,KREFN[19],KREFN[18],KREFN[17],KREFN[16],KREFN[15],KREFN[14],KREFN[13],KREFN[12],KREFN[11],KREFN[10],KREFN[9],KREFN[8],KREFN[7],KREFN[6],KREFN[5],KREFN[4],KREFN[3],KREFN[2],KREFN[1],KREFN[0]}    ,  H  ,  COR  ,  GR  ,  PR  ,  DR[23:0]   ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFRS (  DR[23]  ,  RSG  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_19 (  DR[19]  ,  RSG  ,  AR[19]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_18 (  DR[18]  ,  RSG  ,  AR[18]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_17 (  DR[17]  ,  RSG  ,  AR[17]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_16 (  DR[16]  ,  RSG  ,  AR[16]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_15 (  DR[15]  ,  RSG  ,  AR[15]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_14 (  DR[14]  ,  RSG  ,  AR[14]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_13 (  DR[13]  ,  RSG  ,  AR[13]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_12 (  DR[12]  ,  RSG  ,  AR[12]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_11 (  DR[11]  ,  RSG  ,  AR[11]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_10 (  DR[10]  ,  RSG  ,  AR[10]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_9 (  DR[9]  ,  RSG  ,  AR[9]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_8 (  DR[8]  ,  RSG  ,  AR[8]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_7 (  DR[7]  ,  RSG  ,  AR[7]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_6 (  DR[6]  ,  RSG  ,  AR[6]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_5 (  DR[5]  ,  RSG  ,  AR[5]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_4 (  DR[4]  ,  RSG  ,  AR[4]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_3 (  DR[3]  ,  RSG  ,  AR[3]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_2 (  DR[2]  ,  RSG  ,  AR[2]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_1 (  DR[1]  ,  RSG  ,  AR[1]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORR_0 (  DR[0]  ,  RSG  ,  AR[0]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVM_11 (  KREF[19]  ,  KMN[11]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVM_10 (  KREF[18]  ,  KMN[10]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVM_9 (  KREF[17]  ,  KMN[9]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVM_8 (  KREF[16]  ,  KMN[8]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVM_7 (  KREF[15]  ,  KMN[7]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVM_6 (  KREF[14]  ,  KMN[6]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVM_5 (  KREF[13]  ,  KMN[5]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVM_4 (  KREF[12]  ,  KMN[4]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVM_3 (  KREF[11]  ,  KMN[3]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVM_2 (  KREF[10]  ,  KMN[2]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVM_1 (  KREF[9]  ,  KMN[1]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVM_0 (  KREF[8]  ,  KMN[0]  ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CPAM (   { Z,Z,Z,Z,AR[19],AR[18],AR[17],AR[16],AR[15],AR[14],AR[13],AR[12],AR[11],AR[10],AR[9],AR[8],AR[7],AR[6],AR[5],AR[4],AR[3],AR[2],AR[1],AR[0]}    ,   { H,H,H,H,H,H,H,H,H,H,H,H,KMN[11],KMN[10],KMN[9],KMN[8],KMN[7],KMN[6],KMN[5],KMN[4],KMN[3],KMN[2],KMN[1],KMN[0]}    ,  Z  ,  MORE  ,  GM  ,  PM  ,  DM[23:0]   ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXM (  WEB  ,  MOV  ,  MORE  ,  MOVD  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  RMOV (  MOVD  ,  INB[2]  ,  H  ,  CLKB[1]  ,  MOV  ,  MOVN  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_19 (  K2[19]  ,  K2N[19]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_18 (  K2[18]  ,  K2N[18]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_17 (  K2[17]  ,  K2N[17]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_16 (  K2[16]  ,  K2N[16]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_15 (  K2[15]  ,  K2N[15]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_14 (  K2[14]  ,  K2N[14]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_13 (  K2[13]  ,  K2N[13]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_12 (  K2[12]  ,  K2N[12]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_11 (  K2[11]  ,  K2N[11]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_10 (  K2[10]  ,  K2N[10]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_9 (  K2[9]  ,  K2N[9]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_8 (  K2[8]  ,  K2N[8]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_7 (  K2[7]  ,  K2N[7]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_6 (  K2[6]  ,  K2N[6]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_5 (  K2[5]  ,  K2N[5]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_4 (  K2[4]  ,  K2N[4]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_3 (  K2[3]  ,  K2N[3]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_2 (  K2[2]  ,  K2N[2]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_1 (  K2[1]  ,  K2N[1]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVK_0 (  K2[0]  ,  K2N[0]  ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CPAC (   { Z,Z,Z,Z,K1[19],K1[18],K1[17],K1[16],K1[15],K1[14],K1[13],K1[12],K1[11],K1[10],K1[9],K1[8],K1[7],K1[6],K1[5],K1[4],K1[3],K1[2],K1[1],K1[0]}    ,   { H,H,H,H,K2N[19],K2N[18],K2N[17],K2N[16],K2N[15],K2N[14],K2N[13],K2N[12],K2N[11],K2N[10],K2N[9],K2N[8],K2N[7],K2N[6],K2N[5],K2N[4],K2N[3],K2N[2],K2N[1],K2N[0]}    ,  H  ,  COC  ,  GC  ,  PC  ,  DC[23:0]   ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORC_3 (  DC[19]  ,  DC[23]  ,  AC[3]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORC_2 (  DC[18]  ,  DC[23]  ,  AC[2]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORC_1 (  DC[17]  ,  DC[23]  ,  AC[1]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XORC_0 (  DC[16]  ,  DC[23]  ,  AC[0]  ,   { VDD,VSS}    );
DG_OR2_2X1 #( .circuit( "async" ) )  OR_C0 (  AC[0]  ,  AC[1]  ,  OC0  ,   { VDD,VSS}    );
DG_OR2_2X1 #( .circuit( "async" ) )  OR_C1 (  AC[2]  ,  AC[3]  ,  OC1  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_C (  OC0  ,  OC1  ,  CLOSE  ,   { VDD,VSS}    );
DG_AND2_3X1 #( .circuit( "async" ) )  AND_T (  RC[4]  ,  RC[5]  ,  RC[6]  ,  TURN  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVT (  TURN  ,  TURNN  ,   { VDD,VSS}    );
DG_AND2_4X1 #( .circuit( "async" ) )  AND_H (  CLOSE  ,  MOV  ,  RULE[1]  ,  TURNN  ,  HOLD  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVH (  HOLD  ,  HOLDN  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INVR (  RULE[0]  ,  R0N  ,   { VDD,VSS}    );
DG_OR2_2X1 #( .circuit( "async" ) )  OR_W (  R0N  ,  DONE  ,  FREE  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND_G (  HOLDN  ,  FREE  ,  GON  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MXG (  ENB  ,  GO  ,  GON  ,  GOD  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  RGO (  GOD  ,  INB[2]  ,  R0N  ,  CLKB[1]  ,  GO  ,  GOQN  ,   { VDD,VSS}    );
endmodule