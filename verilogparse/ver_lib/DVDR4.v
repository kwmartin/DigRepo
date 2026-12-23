`include "TECH_DIG.inc"

module DVDR4
(
  output wire [3:0] OUT,
  input wire INIT,
  input wire CLK,
  input wire VDD,VSS
);
wire AND_0 ;
wire AND_1 ;
wire Q0N ;
wire Q1N ;
wire Q2N ;
wire Q3N ;
wire Q0 ;
wire Q1 ;
wire Q2 ;
wire Q3 ;

TFF  TFF_0 (  Q0  ,  VDD  ,  INIT  ,  Q0N  ,  CLK  ,   VDD, VSS    );
DG_AND2_2X1  AND0 (  Q0  ,  Q1  ,  AND_0  ,   VDD, VSS    );
TFF  TFF_1 (  Q1  ,  Q0  ,  INIT  ,  Q1N  ,  CLK  ,   VDD, VSS    );
TFF  TFF_2 (  Q2  ,  AND_0  ,  INIT  ,  Q2N  ,  CLK  ,   VDD, VSS    );
DG_AND2_2X1  AND1 (  AND_0  ,  Q2  ,  AND_1  ,   VDD, VSS    );
TFF  TFF_3 (  Q3  ,  AND_1  ,  INIT  ,  Q3N  ,  CLK  ,   VDD, VSS    );
assign #1  OUT[3:0]   =    { Q3,Q2,Q1,Q0}    ;
// wire [3:0] OUT;
endmodule
