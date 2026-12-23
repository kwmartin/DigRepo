`include "TECH_DIG.inc"

`timescale 1ps / 1fs
module QD_DDFS5
#(
  parameter circuit = "subcirc"
)
(
  input wire [33:0] FRQ,
  input wire INIT,
  input wire CLK,
  input wire VDD,
  input wire VSS,
  output wire [15:0] SINE,
  output wire [15:0] COS
);
wire [15:0] RMSN ;
wire [17:0] QD_ ;
wire [17:0] RL_ ;
wire [15:0] RMCS ;


QD_ACCUM5
#(
.circuit ( "subcirc" )
)
ACCUM ( 
 .FRQ( FRQ[33:0] ),
 .INIT( INIT ),
 .CLK( CLK ),
 .VDD( VDD ),
 .VSS( VSS ),
 .RL_( RL_[17:0] ),
 .QD_( QD_[17:0] )
);


Sine5
#(
.circuit ( "subcirc" )
)
COS_LU5 ( 
 .R0_( RL_[17:0] ),
 .INIT( INIT ),
 .CLK( CLK ),
 .COS( RMSN[15:0] ),
 .OUT( COS[15:0] ),
 .ROM_( RMCS[15:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


Sine5
#(
.circuit ( "subcirc" )
)
SIN_LU5 ( 
 .R0_( QD_[17:0] ),
 .INIT( INIT ),
 .CLK( CLK ),
 .COS( RMCS[15:0] ),
 .OUT( SINE[15:0] ),
 .ROM_( RMSN[15:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);

// subcirc //
endmodule
