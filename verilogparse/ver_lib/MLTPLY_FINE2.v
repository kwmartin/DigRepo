`include "TECH_DIG.inc"

`timescale 1s / 1fs
module MLTPLY_FINE2
#(
  parameter nbits = 20
)
(
  input wire [7:0] k,
  input wire [nbits-1:0] IN,
  output wire [7:0] OUT,
  input wire VDD,
  input wire VSS
);
wire [15:0] F ;
wire [nbits-1:0] H ;
wire G2 ;
wire P2 ;
wire CO2 ;
wire [nbits-1:0] G ;

MULT_25P125 #( 16 )  MLT1 (  IN[nbits-1:0]  ,  G[nbits-1:0]  , VDD , VSS );
MULT_4BITS #( 16 , 7 )  MLT2 (  G[nbits-1:0]  ,  k[7:4]   ,  H[nbits-1:0]  , VDD , VSS );

ADDR
#(
.nbits ( 8 )
)
ADDR0 ( 
 .A( H[7:0] ),
 .B( F[7:0] ),
 .CI( VSS ),
 .CO( CO2 ),
 .G( G2 ),
 .P( P2 ),
 .S( OUT[7:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);

MULT_4BITS #( 16 , 11 )  MLT3 (  G[nbits-1:0]  ,  k[3:0]   ,  F[15:0]   , VDD , VSS );
// Synchronous //

endmodule
