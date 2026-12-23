`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CSA24_A2P2E.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CSA24_A2P2E.sym

module CSA24_A2P2E
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [23:0] A,
  input wire [23:0] B,
  output wire [24:0] CRY,
  input wire ENBL,
  output wire [24:0] SUM,
  input wire VDD,VSS
);
wire [24:1] CRY_ ;
wire [23:0] SUM_ ;

DG_INV4_1X1 #( .circuit( "async" ) )  INV_24 (  CRY_[24]  ,  CRY[24]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_23 (  CRY_[23]  ,  CRY[23]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_22 (  CRY_[22]  ,  CRY[22]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_21 (  CRY_[21]  ,  CRY[21]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_20 (  CRY_[20]  ,  CRY[20]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_19 (  CRY_[19]  ,  CRY[19]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_18 (  CRY_[18]  ,  CRY[18]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_17 (  CRY_[17]  ,  CRY[17]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_16 (  CRY_[16]  ,  CRY[16]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_15 (  CRY_[15]  ,  CRY[15]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_14 (  CRY_[14]  ,  CRY[14]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_13 (  CRY_[13]  ,  CRY[13]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_12 (  CRY_[12]  ,  CRY[12]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_11 (  CRY_[11]  ,  CRY[11]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_10 (  CRY_[10]  ,  CRY[10]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_9 (  CRY_[9]  ,  CRY[9]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_8 (  CRY_[8]  ,  CRY[8]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_7 (  CRY_[7]  ,  CRY[7]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_6 (  CRY_[6]  ,  CRY[6]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_5 (  CRY_[5]  ,  CRY[5]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_4 (  CRY_[4]  ,  CRY[4]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_3 (  CRY_[3]  ,  CRY[3]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  AB_AC_BC (  A[1]  ,  B[1]  ,  ENBL  ,  CRY[2]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  EXOR_0 (  A[1]  ,  B[1]  ,  ENBL  ,  SUM[1]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_1 (  SUM_[0]  ,  SUM[0]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXNOR_2 (  A[0]  ,  B[0]  ,  SUM_[0]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_25 (  CRY_[1]  ,  CRY[1]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  NAND_26 (  A[0]  ,  B[0]  ,  CRY_[1]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_27 (  CRY[0]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_28 (  SUM[23]  ,  SUM[24]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_23 (  A[23]  ,  B[23]  ,  SUM_[23]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_22 (  A[22]  ,  B[22]  ,  SUM_[22]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_21 (  A[21]  ,  B[21]  ,  SUM_[21]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_20 (  A[20]  ,  B[20]  ,  SUM_[20]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_19 (  A[19]  ,  B[19]  ,  SUM_[19]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_18 (  A[18]  ,  B[18]  ,  SUM_[18]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_17 (  A[17]  ,  B[17]  ,  SUM_[17]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_16 (  A[16]  ,  B[16]  ,  SUM_[16]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_15 (  A[15]  ,  B[15]  ,  SUM_[15]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_14 (  A[14]  ,  B[14]  ,  SUM_[14]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_13 (  A[13]  ,  B[13]  ,  SUM_[13]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_12 (  A[12]  ,  B[12]  ,  SUM_[12]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_11 (  A[11]  ,  B[11]  ,  SUM_[11]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_10 (  A[10]  ,  B[10]  ,  SUM_[10]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_9 (  A[9]  ,  B[9]  ,  SUM_[9]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_8 (  A[8]  ,  B[8]  ,  SUM_[8]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_7 (  A[7]  ,  B[7]  ,  SUM_[7]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_6 (  A[6]  ,  B[6]  ,  SUM_[6]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_5 (  A[5]  ,  B[5]  ,  SUM_[5]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_4 (  A[4]  ,  B[4]  ,  SUM_[4]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_3 (  A[3]  ,  B[3]  ,  SUM_[3]  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXOR_2 (  A[2]  ,  B[2]  ,  SUM_[2]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_24 (  A[23]  ,  B[23]  ,  CRY_[24]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_23 (  A[22]  ,  B[22]  ,  CRY_[23]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_22 (  A[21]  ,  B[21]  ,  CRY_[22]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_21 (  A[20]  ,  B[20]  ,  CRY_[21]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_20 (  A[19]  ,  B[19]  ,  CRY_[20]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_19 (  A[18]  ,  B[18]  ,  CRY_[19]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_18 (  A[17]  ,  B[17]  ,  CRY_[18]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_17 (  A[16]  ,  B[16]  ,  CRY_[17]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_16 (  A[15]  ,  B[15]  ,  CRY_[16]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_15 (  A[14]  ,  B[14]  ,  CRY_[15]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_14 (  A[13]  ,  B[13]  ,  CRY_[14]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_13 (  A[12]  ,  B[12]  ,  CRY_[13]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_12 (  A[11]  ,  B[11]  ,  CRY_[12]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_11 (  A[10]  ,  B[10]  ,  CRY_[11]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_10 (  A[9]  ,  B[9]  ,  CRY_[10]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_9 (  A[8]  ,  B[8]  ,  CRY_[9]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_8 (  A[7]  ,  B[7]  ,  CRY_[8]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_7 (  A[6]  ,  B[6]  ,  CRY_[7]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_6 (  A[5]  ,  B[5]  ,  CRY_[6]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_5 (  A[4]  ,  B[4]  ,  CRY_[5]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_4 (  A[3]  ,  B[3]  ,  CRY_[4]  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  EXNOR_3 (  A[2]  ,  B[2]  ,  CRY_[3]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_23 (  SUM_[23]  ,  SUM[23]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_22 (  SUM_[22]  ,  SUM[22]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_21 (  SUM_[21]  ,  SUM[21]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_20 (  SUM_[20]  ,  SUM[20]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_19 (  SUM_[19]  ,  SUM[19]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_18 (  SUM_[18]  ,  SUM[18]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_17 (  SUM_[17]  ,  SUM[17]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_16 (  SUM_[16]  ,  SUM[16]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_15 (  SUM_[15]  ,  SUM[15]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_14 (  SUM_[14]  ,  SUM[14]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_13 (  SUM_[13]  ,  SUM[13]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_12 (  SUM_[12]  ,  SUM[12]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_11 (  SUM_[11]  ,  SUM[11]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_10 (  SUM_[10]  ,  SUM[10]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_9 (  SUM_[9]  ,  SUM[9]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_8 (  SUM_[8]  ,  SUM[8]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_7 (  SUM_[7]  ,  SUM[7]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_6 (  SUM_[6]  ,  SUM[6]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_5 (  SUM_[5]  ,  SUM[5]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_4 (  SUM_[4]  ,  SUM[4]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_3 (  SUM_[3]  ,  SUM[3]  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_2_2 (  SUM_[2]  ,  SUM[2]  ,   { VDD,VSS}    );
endmodule