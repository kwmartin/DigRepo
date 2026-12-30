`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_REG20.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_REG20.sym

module KM_REG20
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [19:0] D,
  input wire RST,
  input wire CLK,
  output wire [19:0] QP,
  output wire [19:0] QN,
  input wire VDD,VSS
);
wire net10 ;
wire net11 ;
wire net12 ;
wire net13 ;
wire net14 ;
wire net15 ;
wire [1:0] net16 ;
wire net17 ;
wire net18 ;
wire net19 ;
wire net20 ;
wire net21 ;
wire net22 ;
wire net23 ;
wire [1:0] net24 ;
wire net25 ;
wire net26 ;
wire net27 ;
wire net28 ;
wire net29 ;
wire net30 ;
wire net31 ;
wire net32 ;
wire [1:0] net33 ;
wire net1 ;
wire net2 ;
wire net3 ;
wire net4 ;
wire net5 ;
wire net6 ;
wire net7 ;
wire [1:0] net8 ;
wire net9 ;

DG_DR_3X2 #( .circuit( "sync" ) )  D__19 (  D[19]  ,  RST  ,  CLK  ,  QP[19]  ,  QN[19]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__18 (  D[18]  ,  RST  ,  CLK  ,  QP[18]  ,  QN[18]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__17 (  D[17]  ,  RST  ,  CLK  ,  QP[17]  ,  QN[17]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__16 (  D[16]  ,  RST  ,  CLK  ,  QP[16]  ,  QN[16]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__15 (  D[15]  ,  RST  ,  CLK  ,  QP[15]  ,  QN[15]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__14 (  D[14]  ,  RST  ,  CLK  ,  QP[14]  ,  QN[14]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__13 (  D[13]  ,  RST  ,  CLK  ,  QP[13]  ,  QN[13]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__12 (  D[12]  ,  RST  ,  CLK  ,  QP[12]  ,  QN[12]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__11 (  D[11]  ,  RST  ,  CLK  ,  QP[11]  ,  QN[11]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__10 (  D[10]  ,  RST  ,  CLK  ,  QP[10]  ,  QN[10]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__9 (  D[9]  ,  RST  ,  CLK  ,  QP[9]  ,  QN[9]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__8 (  D[8]  ,  RST  ,  CLK  ,  QP[8]  ,  QN[8]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__7 (  D[7]  ,  RST  ,  CLK  ,  QP[7]  ,  QN[7]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__6 (  D[6]  ,  RST  ,  CLK  ,  QP[6]  ,  QN[6]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__5 (  D[5]  ,  RST  ,  CLK  ,  QP[5]  ,  QN[5]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__4 (  D[4]  ,  RST  ,  CLK  ,  QP[4]  ,  QN[4]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__3 (  D[3]  ,  RST  ,  CLK  ,  QP[3]  ,  QN[3]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__2 (  D[2]  ,  RST  ,  CLK  ,  QP[2]  ,  QN[2]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__1 (  D[1]  ,  RST  ,  CLK  ,  QP[1]  ,  QN[1]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D__0 (  D[0]  ,  RST  ,  CLK  ,  QP[0]  ,  QN[0]  ,   { VDD,VSS}    );
DG_TLDR_5X2 #( .circuit( "sync" ) )  X1 (  net1  ,  net2  ,  net3  ,  net4  ,  net5  ,  net6  ,  net7  ,   net8_1, net8_0    );
DG_TLDR_5X2 #( .circuit( "sync" ) )  X2 (  net9  ,  net10  ,  net11  ,  net12  ,  net13  ,  net14  ,  net15  ,   net16_1, net16_0    );
DG_TLDER_5X2 #( .circuit( "sync" ) )  X3 (  net17  ,  net18  ,  net19  ,  net20  ,  net21  ,  net22  ,  net23  ,   net24_1, net24_0    );
DG_DLUR_6X2 #( .circuit( "sync" ) )  X4 (  net25  ,  net26  ,  net27  ,  net28  ,  net29  ,  net30  ,  net31  ,  net32  ,   net33_1, net33_0    );
endmodule