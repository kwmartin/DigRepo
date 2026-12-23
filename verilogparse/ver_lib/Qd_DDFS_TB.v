`include "TECH_DIG.inc"

`timescale 1ps / 10fs
module Qd_DDFS_TB #(
  parameter circuit = "subcirc"
)
(
  output wire [11:0] SINE,
  output wire [11:0] COS,
  input wire [19:0] FRQ,
  input wire [15:0] R0R_SET,
  input wire [11:0] R1R_SET,
  input wire [11:0] R4R_SET,
  input wire INIT,
  input wire CLK,
  input wire VDD,
  input wire VSS,
  input wire [15:0] R0Q_SET,
  input wire [11:0] R1Q_SET,
  input wire [11:0] R4Q_SET
);
Qd_DDFS
#(
.circuit ( "subcirc" )
)
Qd_Ddfs ( 
 .FRQ( FRQ[19:0] ),
 .R0R_SET( R0R_SET[15:0] ),
 .R1R_SET( R1R_SET[11:0] ),
 .R4R_SET( R4R_SET[11:0] ),
 .R0Q_SET( R0Q_SET[15:0] ),
 .R1Q_SET( R1Q_SET[11:0] ),
 .R4Q_SET( R4Q_SET[11:0] ),
 .INIT( INIT ),
 .CLK( CLK ),
 .VDD( VDD ),
 .VSS( VSS ),
 .SINE( SINE[11:0] ),
 .COS( COS[11:0] )
);

// subcirc //
endmodule