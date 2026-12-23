`include "TECH_DIG.inc"

`timescale 1ps / 10fs
module Qd_DDFS
#(
  parameter circuit = "subcirc"
)
(
  input wire [19:0] FRQ,
  input wire [15:0] R0R_SET,
  input wire [11:0] R1R_SET,
  input wire [11:0] R4R_SET,
  input wire [15:0] R0Q_SET,
  input wire [11:0] R1Q_SET,
  input wire [11:0] R4Q_SET,
  input wire INIT,
  input wire CLK,
  input wire VDD,
  input wire VSS,
  output wire [11:0] SINE,
  output wire [11:0] COS
);
wire [15:0] QD_ ;
wire [15:0] RL_ ;


Qd_Accum
#(
.circuit ( "subcirc" )
)
Qd_Accum ( 
 .FRQ( FRQ[19:0] ),
 .R0R_SET( R0R_SET[15:0] ),
 .INIT( INIT ),
 .CLK( CLK ),
 .VDD( VDD ),
 .VSS( VSS ),
 .RL_( RL_[15:0] ),
 .R0Q_SET( R0Q_SET[15:0] ),
 .QD_( QD_[15:0] )
);


Sine
#(
.circuit ( "subcircq" )
)
SINE1 ( 
 .R0_( RL_[15:0] ),
 .R1SET( R1R_SET[11:0] ),
 .R2SET( VSS ),
 .R5SET( R4R_SET[11:0] ),
 .INIT( INIT ),
 .CLK( CLK ),
 .VDD( VDD ),
 .VSS( VSS ),
 .OUT( SINE[11:0] )
);


Sine
#(
.circuit ( "subcirc" )
)
COS1 ( 
 .R0_( QD_[15:0] ),
 .R1SET( R1Q_SET[11:0] ),
 .R2SET( VSS ),
 .R5SET( R4Q_SET[11:0] ),
 .INIT( INIT ),
 .CLK( CLK ),
 .VDD( VDD ),
 .VSS( VSS ),
 .OUT( COS[11:0] )
);

// subcirc //
endmodule
