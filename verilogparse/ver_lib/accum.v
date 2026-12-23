`timescale 1s / 10fs
module Accum
#(
  parameter circuit = "subcirc"
)
(
  output wire [15:0] R0_,
  input wire [19:0] FRQ,
  input wire [15:0] R0_SET,
  input wire INIT,
  input wire CLK,
  input wire VDD,
  input wire VSS
);
wire [4:0] R1_ ;
wire CLKB ;
wire [3:0] ADDR1_ ;
wire CO0 ;
wire CO1 ;
wire [15:0] ADDR0_ ;

addr
#(
.nbits ( 16 ) ,
.circuit ( "async" )
)
ADDR0 ( 
 .A( FRQ[19:4] ),
 .CI( VSS ),
 .QP( ADDR0_[15:0] ),
 .B( R0_SET[15:0] ),
 .CO( CO0 )
);


addr
#(
.nbits ( 4 ) ,
.circuit ( "async" )
)
ADDR1 ( 
 .A( FRQ[3:0] ),
 .CI( VSS ),
 .QP( ADDR1_[3:0] ),
 .B( R1_[3:0] ),
 .CO( CO1 )
);


rgstr
#(
.nbits ( 16 ) ,
.nregs ( 1 ) ,
.circuit ( "sync" )
)
R0 ( 
 .IN( ADDR0_[15:0] ),
 .INIT( INIT ),
 .QP( R0_[15:0] ),
 .SET( R0_SET[15:0] ),
 .CLK( CLKB )
);


regstr
#(
.nbits ( 5 ) ,
.nregs ( 1 ) ,
.circuit ( "sync" )
)
R2 ( 
 .IN( {CO1,ADDR1_[3:0]} ),
 .CLK( CLKB ),
 .QP( R1_[4:0] ),
 .INIT( INIT )
);


buf
#(
.circuit ( "async" )
)
BUF1 ( 
 .IN( CLK ),
 .OUT( CLKB )
);

// subcirc //
endmodule
