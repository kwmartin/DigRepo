`include "TECH_DIG.inc"

`timescale 1s / 10fs
module Qd_Accum
#(
  parameter circuit = "subcirc"
)
(
  input wire [19:0] FRQ,
  input wire [15:0] R0R_SET,
  input wire INIT,
  input wire CLK,
  input wire VDD,
  input wire VSS,
  output reg [15:0] RL_,
  input wire [15:0] R0Q_SET,
  output reg [15:0] QD_
);
wire CLKB ;
wire CO0Q ;
wire CO0R ;
wire CO1Q ;
wire CO1R ;
wire [3:0] ADDR1Q_ ;
wire [15:0] ADDR0R_ ;
wire [15:0] ADDR0Q_ ;
wire [4:0] R1R_ ;
wire [3:0] ADDR1R_ ;
wire [4:0] R1Q_ ;


regstr
#(
.nbits ( 5 ) ,
.nregs ( 1 ) ,
.circuit ( "sync" )
)
R1R ( 
 .IN( {CO1R,ADDR1R_[3:0]} ),
 .CLK( CLKB ),
 .QP( R1R_[4:0] ),
 .INIT( INIT )
);


rgstr
#(
.nbits ( 16 ) ,
.nregs ( 1 ) ,
.circuit ( "sync" )
)
R0R ( 
 .IN( ADDR0R_[15:0] ),
 .INIT( INIT ),
 .QP( RL_[15:0] ),
 .SET( R0R_SET[15:0] ),
 .CLK( CLKB )
);


addr
#(
.nbits ( 16 ) ,
.circuit ( "async" )
)
ADDR0R ( 
 .A( FRQ[19:4] ),
 .CI( R1R_[4] ),
 .S( ADDR0R_[15:0] ),
 .B( RL_[15:0] ),
 .CO( CO0R )
);


addr
#(
.nbits ( 4 ) ,
.circuit ( "async" )
)
ADDR1R ( 
 .A( FRQ[3:0] ),
 .CI( VSS ),
 .S( ADDR1R_[3:0] ),
 .B( R1R_[3:0] ),
 .CO( CO1R )
);


regstr
#(
.nbits ( 5 ) ,
.nregs ( 1 ) ,
.circuit ( "sync" )
)
R1Q ( 
 .IN( {CO1Q,ADDR1Q_[3:0]} ),
 .CLK( CLKB ),
 .QP( R1Q_[4:0] ),
 .INIT( INIT )
);


rgstr
#(
.nbits ( 16 ) ,
.nregs ( 1 ) ,
.circuit ( "sync" )
)
R0Q ( 
 .IN( ADDR0Q_[15:0] ),
 .INIT( INIT ),
 .QP( QD_[15:0] ),
 .SET( R0Q_SET[15:0] ),
 .CLK( CLKB )
);


addr
#(
.nbits ( 16 ) ,
.circuit ( "async" )
)
ADDR0Q ( 
 .A( FRQ[19:4] ),
 .CI( R1Q_[4] ),
 .S( ADDR0Q_[15:0] ),
 .B( QD_[15:0] ),
 .CO( CO0Q )
);


addr
#(
.nbits ( 4 ) ,
.circuit ( "async" )
)
ADDR1Q ( 
 .A( FRQ[3:0] ),
 .CI( VSS ),
 .S( ADDR1Q_[3:0] ),
 .B( R1Q_[3:0] ),
 .CO( CO1Q )
);

DG_BUF20_1X1 #( .circuit( "async" ) )  X1 (  CLK  ,  CLKB  ,   VDD, VSS    );
// subcirc //
endmodule
