`include "TECH_DIG.inc"

module TFF
(
  output wire QP,
  input wire T,
  input wire RST,
  output wire QN,
  input wire CLK,
  input wire VDD,VSS
);
wire NOR_0 ;
wire NOR_1 ;
wire D0 ;
wire TN ;

DG_DR_3X2  DFF_0 (  D0  ,  RST  ,  CLK  ,  QP  ,  QN  ,   VDD, VSS    );
DG_NOR1_2X1  Nor_2 (  NOR_0  ,  NOR_1  ,  D0  ,   VDD, VSS    );
DG_NOR1_2X1  Nor_0 (  QP  ,  T  ,  NOR_0  ,   VDD, VSS    );
DG_NOR1_2X1  Nor_1 (  QN  ,  TN  ,  NOR_1  ,   VDD, VSS    );
DG_INV1_1X1  INV3 (  T  ,  TN  ,   VDD, VSS    );
endmodule
