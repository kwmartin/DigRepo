`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_MX_2X20.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_MX_2X20.sym

module KM_MX_2X20
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire SLCT,
  input wire [19:0] RLI,
  input wire [19:0] QDI,
  output wire [19:0] O,
  input wire VDD,VSS
);
wire SLCTN ;

DG_INV20_1X1 #( .circuit( "async" ) )  BUF_0 (  SLCT  ,  SLCTN  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_19 (  SLCTN  ,  QDI[19]  ,  RLI[19]  ,  O[19]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_18 (  SLCTN  ,  QDI[18]  ,  RLI[18]  ,  O[18]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_17 (  SLCTN  ,  QDI[17]  ,  RLI[17]  ,  O[17]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_16 (  SLCTN  ,  QDI[16]  ,  RLI[16]  ,  O[16]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_15 (  SLCTN  ,  QDI[15]  ,  RLI[15]  ,  O[15]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_14 (  SLCTN  ,  QDI[14]  ,  RLI[14]  ,  O[14]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_13 (  SLCTN  ,  QDI[13]  ,  RLI[13]  ,  O[13]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_12 (  SLCTN  ,  QDI[12]  ,  RLI[12]  ,  O[12]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_11 (  SLCTN  ,  QDI[11]  ,  RLI[11]  ,  O[11]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_10 (  SLCTN  ,  QDI[10]  ,  RLI[10]  ,  O[10]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_9 (  SLCTN  ,  QDI[9]  ,  RLI[9]  ,  O[9]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_8 (  SLCTN  ,  QDI[8]  ,  RLI[8]  ,  O[8]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_7 (  SLCTN  ,  QDI[7]  ,  RLI[7]  ,  O[7]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_6 (  SLCTN  ,  QDI[6]  ,  RLI[6]  ,  O[6]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_5 (  SLCTN  ,  QDI[5]  ,  RLI[5]  ,  O[5]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_4 (  SLCTN  ,  QDI[4]  ,  RLI[4]  ,  O[4]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_3 (  SLCTN  ,  QDI[3]  ,  RLI[3]  ,  O[3]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_2 (  SLCTN  ,  QDI[2]  ,  RLI[2]  ,  O[2]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_1 (  SLCTN  ,  QDI[1]  ,  RLI[1]  ,  O[1]  ,   { VDD,VSS}    );
KM_MXB4_3X1 #( .circuit( "async" ) )  MUX_0 (  SLCTN  ,  QDI[0]  ,  RLI[0]  ,  O[0]  ,   { VDD,VSS}    );
endmodule