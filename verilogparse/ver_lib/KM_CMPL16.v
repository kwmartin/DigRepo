`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_CMPL16.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_CMPL16.sym

module KM_CMPL16
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire INVRT,
  input wire [15:0] IN,
  output wire [15:0] OUT,
  input wire VDD,VSS
);
wire [15:0] INN ;
wire INVRTN ;

DG_INV16_1X1 #( .circuit( "async" ) )  BUF_1 (  INVRT  ,  INVRTN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_15 (  IN[15]  ,  INN[15]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_14 (  IN[14]  ,  INN[14]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_13 (  IN[13]  ,  INN[13]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_12 (  IN[12]  ,  INN[12]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_11 (  IN[11]  ,  INN[11]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_10 (  IN[10]  ,  INN[10]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_9 (  IN[9]  ,  INN[9]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_8 (  IN[8]  ,  INN[8]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_7 (  IN[7]  ,  INN[7]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_6 (  IN[6]  ,  INN[6]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_5 (  IN[5]  ,  INN[5]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_4 (  IN[4]  ,  INN[4]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_3 (  IN[3]  ,  INN[3]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_2 (  IN[2]  ,  INN[2]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_1 (  IN[1]  ,  INN[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_0 (  IN[0]  ,  INN[0]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_15 (  INVRTN  ,  INN[15]  ,  IN[15]  ,  OUT[15]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_14 (  INVRTN  ,  INN[14]  ,  IN[14]  ,  OUT[14]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_13 (  INVRTN  ,  INN[13]  ,  IN[13]  ,  OUT[13]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_12 (  INVRTN  ,  INN[12]  ,  IN[12]  ,  OUT[12]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_11 (  INVRTN  ,  INN[11]  ,  IN[11]  ,  OUT[11]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_10 (  INVRTN  ,  INN[10]  ,  IN[10]  ,  OUT[10]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_9 (  INVRTN  ,  INN[9]  ,  IN[9]  ,  OUT[9]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_8 (  INVRTN  ,  INN[8]  ,  IN[8]  ,  OUT[8]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_7 (  INVRTN  ,  INN[7]  ,  IN[7]  ,  OUT[7]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_6 (  INVRTN  ,  INN[6]  ,  IN[6]  ,  OUT[6]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_5 (  INVRTN  ,  INN[5]  ,  IN[5]  ,  OUT[5]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_4 (  INVRTN  ,  INN[4]  ,  IN[4]  ,  OUT[4]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_3 (  INVRTN  ,  INN[3]  ,  IN[3]  ,  OUT[3]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_2 (  INVRTN  ,  INN[2]  ,  IN[2]  ,  OUT[2]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_1 (  INVRTN  ,  INN[1]  ,  IN[1]  ,  OUT[1]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_0 (  INVRTN  ,  INN[0]  ,  IN[0]  ,  OUT[0]  ,   { VDD,VSS}    );
endmodule