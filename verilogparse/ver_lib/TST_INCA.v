`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_INCA.sch

module TST_INCA #(
  parameter circuit = "async"
)
(
  output wire [15:0] S,
  input wire VDD,VSS,
  input wire [15:0] A,
  input wire INC
);
wire PN0 ;
wire PN1 ;
wire [15:0] SB ;
wire NOR_1 ;
wire NOR_2 ;
wire NOR_3 ;
wire COB0 ;
wire COB1 ;
wire COB2 ;
wire COB3 ;
wire COC0 ;
wire COC1 ;
wire COC2 ;
wire COD0 ;
wire COD1 ;
wire COD2 ;
wire COD3 ;
wire COE0 ;
wire COE1 ;
wire COE2 ;
wire [15:0] SC ;
wire [15:0] SD ;
wire [14:0] SE ;
wire PBN0 ;
wire PBN1 ;
wire PBN2 ;
wire PBN3 ;
wire PCN0 ;
wire PCN1 ;
wire PCN2 ;
wire PDN0 ;
wire PDN1 ;
wire PDN2 ;
wire PDN3 ;
wire PEN0 ;
wire PEN1 ;
wire PEN2 ;
wire INV_0 ;
wire INV_1 ;
wire INV_2 ;
wire INV_4 ;
wire CI1 ;
wire N291 ;
wire CO0 ;
wire CO1 ;
wire CIC1 ;
wire CIC2 ;
wire CID1 ;
wire CID2 ;
wire CID3 ;
wire CIE1 ;
wire CIE2 ;

DG_INV2_1X1 #( .circuit( "async" ) )  INV0 (  PN0  ,  INV_0  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND0 (  INC  ,  INV_0  ,  CI1  ,   { VDD,VSS}    );
KM_INC8 #( .circuit( "async" ) )  INC_0 (  A[7:0]   ,  INC  ,  S[7:0]   ,  CO0  ,  PN0  ,   { VDD,VSS}    );
KM_INC8 #( .circuit( "async" ) )  INC_1 (  A[15:8]   ,  CI1  ,  S[15:8]   ,  CO1  ,  PN1  ,   { VDD,VSS}    );
KM_INC4 #( .circuit( "async" ) )  INC_2 (  A[3:0]   ,  INC  ,  SB[3:0]   ,  COB0  ,  PBN0  ,   { VDD,VSS}    );
KM_INC4 #( .circuit( "async" ) )  INC_3 (  A[7:4]   ,  COB0  ,  SB[7:4]   ,  COB1  ,  PBN1  ,   { VDD,VSS}    );
KM_INC4 #( .circuit( "async" ) )  INC_5 (  A[15:12]   ,  COB2  ,  SB[15:12]   ,  COB3  ,  PBN3  ,   { VDD,VSS}    );
KM_INC4 #( .circuit( "async" ) )  INC_4 (  A[11:8]   ,  COB1  ,  SB[11:8]   ,  COB2  ,  PBN2  ,   { VDD,VSS}    );
KM_INC8 #( .circuit( "async" ) )  INC_6 (  A[7:0]   ,  INC  ,  SC[7:0]   ,  COC0  ,  PCN0  ,   { VDD,VSS}    );
KM_INC4 #( .circuit( "async" ) )  INC_8 (  A[15:12]   ,  CIC2  ,  SC[15:12]   ,  COC2  ,  PCN2  ,   { VDD,VSS}    );
KM_INC4 #( .circuit( "async" ) )  INC_7 (  A[11:8]   ,  CIC1  ,  SC[11:8]   ,  COC1  ,  PCN1  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV1 (  PCN0  ,  INV_1  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND1 (  INC  ,  INV_1  ,  CIC1  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND2 (  INC  ,  NOR_1  ,  CIC2  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR1 (  PCN0  ,  PCN1  ,  NOR_1  ,   { VDD,VSS}    );
KM_INC2 #( .circuit( "async" ) )  INC_11 (  A[13:12]   ,  CID2  ,  SD[13:12]   ,  COD2  ,  PDN2  ,   { VDD,VSS}    );
KM_INC8 #( .circuit( "async" ) )  INC_9 (  A[7:0]   ,  INC  ,  SD[7:0]   ,  COD0  ,  PDN0  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV2 (  PDN0  ,  INV_2  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND3 (  INC  ,  INV_2  ,  CID1  ,   { VDD,VSS}    );
KM_INC4 #( .circuit( "async" ) )  INC_10 (  A[11:8]   ,  CID1  ,  SD[11:8]   ,  COD1  ,  PDN1  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND4 (  INC  ,  NOR_2  ,  CID2  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR2 (  PDN0  ,  PDN1  ,  NOR_2  ,   { VDD,VSS}    );
KM_INC2 #( .circuit( "async" ) )  INC_12 (  A[15:14]   ,  CID3  ,  SD[15:14]   ,  COD3  ,  PDN3  ,   { VDD,VSS}    );
DG_AND2_3X1 #( .circuit( "async" ) )  AND5 (  INC  ,  N291  ,  NOR_2  ,  CID3  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV3 (  PDN2  ,  N291  ,   { VDD,VSS}    );
KM_INC8 #( .circuit( "async" ) )  INC_13 (  A[7:0]   ,  INC  ,  SE[7:0]   ,  COE0  ,  PEN0  ,   { VDD,VSS}    );
KM_INC3 #( .circuit( "async" ) )  INC_14 (  A[14:12]   ,  CIE2  ,  SE[14:12]   ,  COE2  ,  PEN2  ,   { VDD,VSS}    );
KM_INC4 #( .circuit( "async" ) )  INC_15 (  A[11:8]   ,  CIE1  ,  SE[11:8]   ,  COE1  ,  PEN1  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV4 (  PEN0  ,  INV_4  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND6 (  INC  ,  INV_4  ,  CIE1  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND7 (  INC  ,  NOR_3  ,  CIE2  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR3 (  PEN0  ,  PEN1  ,  NOR_3  ,   { VDD,VSS}    );
endmodule