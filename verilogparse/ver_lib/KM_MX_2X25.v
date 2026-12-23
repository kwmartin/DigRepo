`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_MX_2X25.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_MX_2X25.sym

module KM_MX_2X25
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire SLCT,
  input wire [24:0] A,
  input wire [24:0] B,
  output wire [24:0] O,
  input wire VDD,VSS
);
wire SLCTN ;

DG_INV20_1X1 #( .circuit( "async" ) )  BUF_0 (  SLCT  ,  SLCTN  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_24 (  SLCTN  ,  A[24]  ,  B[24]  ,  O[24]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_23 (  SLCTN  ,  A[23]  ,  B[23]  ,  O[23]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_22 (  SLCTN  ,  A[22]  ,  B[22]  ,  O[22]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_21 (  SLCTN  ,  A[21]  ,  B[21]  ,  O[21]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_20 (  SLCTN  ,  A[20]  ,  B[20]  ,  O[20]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_19 (  SLCTN  ,  A[19]  ,  B[19]  ,  O[19]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_18 (  SLCTN  ,  A[18]  ,  B[18]  ,  O[18]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_17 (  SLCTN  ,  A[17]  ,  B[17]  ,  O[17]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_16 (  SLCTN  ,  A[16]  ,  B[16]  ,  O[16]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_15 (  SLCTN  ,  A[15]  ,  B[15]  ,  O[15]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_14 (  SLCTN  ,  A[14]  ,  B[14]  ,  O[14]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_13 (  SLCTN  ,  A[13]  ,  B[13]  ,  O[13]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_12 (  SLCTN  ,  A[12]  ,  B[12]  ,  O[12]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_11 (  SLCTN  ,  A[11]  ,  B[11]  ,  O[11]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_10 (  SLCTN  ,  A[10]  ,  B[10]  ,  O[10]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_9 (  SLCTN  ,  A[9]  ,  B[9]  ,  O[9]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_8 (  SLCTN  ,  A[8]  ,  B[8]  ,  O[8]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_7 (  SLCTN  ,  A[7]  ,  B[7]  ,  O[7]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_6 (  SLCTN  ,  A[6]  ,  B[6]  ,  O[6]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_5 (  SLCTN  ,  A[5]  ,  B[5]  ,  O[5]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_4 (  SLCTN  ,  A[4]  ,  B[4]  ,  O[4]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_3 (  SLCTN  ,  A[3]  ,  B[3]  ,  O[3]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_2 (  SLCTN  ,  A[2]  ,  B[2]  ,  O[2]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_1 (  SLCTN  ,  A[1]  ,  B[1]  ,  O[1]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_0 (  SLCTN  ,  A[0]  ,  B[0]  ,  O[0]  ,   { VDD,VSS}    );
endmodule