`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CORDIC_RECODEB.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CORDIC_RECODEB.sym

module CORDIC_RECODEB
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [13:0] R,
  input wire REV,
  output wire [2:0] GS,
  output wire [6:0] ONE,
  output wire [6:0] TWO,
  output wire [6:0] NEGX,
  input wire VDD,VSS
);
wire [6:0] ONEN ;
wire AGN ;
wire [2:0] AG ;
wire REVB ;
wire [6:0] DIF ;

DG_BUF4_1X1 #( .circuit( "async" ) )  BRV (  REV  ,  REVB  ,   { VDD,VSS}    );
DG_BUF2_1X1 #( .circuit( "async" ) )  B0 (  R[0]  ,  ONE[0]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XO_6 (  R[12]  ,  R[11]  ,  ONE[6]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XO_5 (  R[10]  ,  R[9]  ,  ONE[5]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XO_4 (  R[8]  ,  R[7]  ,  ONE[4]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XO_3 (  R[6]  ,  R[5]  ,  ONE[3]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XO_2 (  R[4]  ,  R[3]  ,  ONE[2]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XO_1 (  R[2]  ,  R[1]  ,  ONE[1]  ,   { VDD,VSS}    );
DG_INV1 #( .circuit( "async" ) )  IO_6 (  ONE[6]  ,  ONEN[6]  ,   { VDD,VSS}    );
DG_INV1 #( .circuit( "async" ) )  IO_5 (  ONE[5]  ,  ONEN[5]  ,   { VDD,VSS}    );
DG_INV1 #( .circuit( "async" ) )  IO_4 (  ONE[4]  ,  ONEN[4]  ,   { VDD,VSS}    );
DG_INV1 #( .circuit( "async" ) )  IO_3 (  ONE[3]  ,  ONEN[3]  ,   { VDD,VSS}    );
DG_INV1 #( .circuit( "async" ) )  IO_2 (  ONE[2]  ,  ONEN[2]  ,   { VDD,VSS}    );
DG_INV1 #( .circuit( "async" ) )  IO_1 (  ONE[1]  ,  ONEN[1]  ,   { VDD,VSS}    );
DG_INV1 #( .circuit( "async" ) )  IO_0 (  ONE[0]  ,  ONEN[0]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XT_6 (  R[13]  ,  R[12]  ,  DIF[6]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XT_5 (  R[11]  ,  R[10]  ,  DIF[5]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XT_4 (  R[9]  ,  R[8]  ,  DIF[4]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XT_3 (  R[7]  ,  R[6]  ,  DIF[3]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XT_2 (  R[5]  ,  R[4]  ,  DIF[2]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XT_1 (  R[3]  ,  R[2]  ,  DIF[1]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XT_0 (  R[1]  ,  R[0]  ,  DIF[0]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AT_6 (  DIF[6]  ,  ONEN[6]  ,  TWO[6]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AT_5 (  DIF[5]  ,  ONEN[5]  ,  TWO[5]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AT_4 (  DIF[4]  ,  ONEN[4]  ,  TWO[4]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AT_3 (  DIF[3]  ,  ONEN[3]  ,  TWO[3]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AT_2 (  DIF[2]  ,  ONEN[2]  ,  TWO[2]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AT_1 (  DIF[1]  ,  ONEN[1]  ,  TWO[1]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AT_0 (  DIF[0]  ,  ONEN[0]  ,  TWO[0]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  XN_6 (  R[13]  ,  REVB  ,  NEGX[6]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  XN_5 (  R[11]  ,  REVB  ,  NEGX[5]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  XN_4 (  R[9]  ,  REVB  ,  NEGX[4]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  XN_3 (  R[7]  ,  REVB  ,  NEGX[3]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  XN_2 (  R[5]  ,  REVB  ,  NEGX[2]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  XN_1 (  R[3]  ,  REVB  ,  NEGX[1]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  XN_0 (  R[1]  ,  REVB  ,  NEGX[0]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XG_2 (  R[12]  ,  R[13]  ,  AG[2]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XG_1 (  R[11]  ,  R[13]  ,  AG[1]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  XG_0 (  R[10]  ,  R[13]  ,  AG[0]  ,   { VDD,VSS}    );
DG_INV1 #( .circuit( "async" ) )  IG (  AG[0]  ,  AGN  ,   { VDD,VSS}    );
DG_BUF2_1X1 #( .circuit( "async" ) )  GG2 (  AG[2]  ,  GS[2]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  GG1 (  AG[1]  ,  AG[0]  ,  GS[1]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  GG0 (  AG[1]  ,  AGN  ,  GS[0]  ,   { VDD,VSS}    );
endmodule