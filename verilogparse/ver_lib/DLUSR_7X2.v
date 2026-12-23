// sch_path: /home/martin/.xschem/xschem_library/../std28_lib/cstmdig28/sch/DLUSR_7X2.sch
module DLUSR_7X2
(
  output wire QP,
  output wire QN,
  input wire CLK,
  input wire INIT,
  input wire D,
  input wire VDD,VSS,
  input wire L,
  input wire LI,
  input wire U,
  input wire I_D
);
wire L_0 ;
wire L_1 ;
wire CN ;
wire CP ;
wire IN ;
wire IP ;
wire SN ;
wire DIN ;
wire N439 ;
wire N511 ;

DG_SNGL2DIFF_1X2  S2D (  L_1  ,  QP  ,  QN  ,   { VDD,VSS}    );
DG_INV2_1X1 #(  "async"  )  INV_0 (  CLK  ,  CN  , VDD , VSS );
DG_INV2_1X1 #(  "async"  )  INV_1 (  CN  ,  CP  , VDD , VSS );
DG_MXN2_3X1  MX1 (  L  ,  LI  ,  D  ,  DIN  ,   { VDD,VSS}    );
DG_MXN2_3X1  MX2 (  U  ,  DIN  ,  N511  ,  N439  ,   { VDD,VSS}    );
DG_INV2_1X1 #(  "async"  )  INV_2 (  L_1  ,  N511  , VDD , VSS );
DG_LTCHSN_6X1  LO (  N439  ,  SN  ,   { IP,IN}    ,   { CP,CN}    ,  L_0  ,   { VDD,VSS}    );
DG_INV2_1X1 #(  "async"  )  INV_3 (  INIT  ,  IN  , VDD , VSS );
DG_INV2_1X1 #(  "async"  )  INV_4 (  IN  ,  IP  , VDD , VSS );
DG_INV2_1X1 #(  "async"  )  INV_5 (  I_D  ,  SN  , VDD , VSS );
DG_LTCHSN_6X1  L1 (  L_0  ,  SN  ,   { IP,IN}    ,   { CN,CP}    ,  L_1  ,   { VDD,VSS}    );
endmodule
