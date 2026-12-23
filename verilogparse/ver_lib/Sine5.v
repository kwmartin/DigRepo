`include "TECH_DIG.inc"

`timescale 1ps / 1fs
module Sine5
#(
  parameter circuit = "subcirc"
)
(
  input wire [17:0] R0_,
  input wire INIT,
  input wire CLK,
  input wire [15:0] COS,
  output wire [15:0] OUT,
  output wire [15:0] ROM_,
  input wire VDD,
  input wire VSS
);
wire [15:0] ADDR3_ ;
wire [15:0] R5_ ;
wire [7:0] FINE ;
wire [7:0] R3_ ;
wire CLK1 ;
wire CLK2 ;
wire CLK3 ;
wire [15:0] R5N ;
wire R1N ;
wire R2N ;
wire R_1 ;
wire R_2 ;
wire [17:17] R0N_ ;
wire [15:0] CMPL0_ ;
wire [15:0] OUTN ;
wire G2 ;
wire G3 ;
wire P2 ;
wire P3 ;
wire [15:0] CMPL1_ ;
wire [15:0] ADDR2_ ;
wire CO2 ;
wire CO3 ;
wire [7:0] R3N ;


ADDR
#(
.nbits ( 16 )
)
ADDR2 ( 
 .A( ROM_[15:0] ),
 .B( {VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,FINE[7:0]} ),
 .CI( VSS ),
 .CO( CO2 ),
 .G( G2 ),
 .P( P2 ),
 .S( ADDR2_[15:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


REGS
#(
.nbits ( 1 )
)
R0 ( 
 .IN( R0_[17] ),
 .INIT( INIT ),
 .QP( R_1 ),
 .SET( VSS ),
 .CLK( CLK2 ),
 .QN( R1N ),
 .VDD( VDD ),
 .VSS( VSS )
);


CMPL
#(
.nbits ( 16 )
)
CMPL0 ( 
 .INVRT( R0_[16] ),
 .IN( R0_[15:0] ),
 .OUT( CMPL0_[15:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


ROM
#(
.naddr ( 8 ) ,
.ndata ( 16 ) ,
.depth ( 256 ) ,
.datfile ( "rom16.mem" )
)
ROM0 ( 
 .ADDR( CMPL0_[15:8] ),
 .INIT( INIT ),
 .CLK( CLK3 ),
 .DATA( ROM_[15:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


REGS
#(
.nbits ( 16 )
)
R5 ( 
 .IN( CMPL1_[15:0] ),
 .INIT( INIT ),
 .QP( R5_[15:0] ),
 .SET( {VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS} ),
 .CLK( CLK ),
 .QN( R5N[15:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


CMPL
#(
.nbits ( 16 )
)
CMPL1 ( 
 .INVRT( R0_[17] ),
 .IN( ADDR2_[15:0] ),
 .OUT( CMPL1_[15:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


ADDR
#(
.nbits ( 16 )
)
ADDR3 ( 
 .A( R5_[15:0] ),
 .B( {VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS} ),
 .CI( R_1 ),
 .CO( CO3 ),
 .G( G3 ),
 .P( P3 ),
 .S( ADDR3_[15:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


REGS
#(
.nbits ( 16 )
)
R6 ( 
 .IN( ADDR3_[15:0] ),
 .INIT( INIT ),
 .QP( OUT[15:0] ),
 .SET( {VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS} ),
 .CLK( CLK ),
 .QN( OUTN[15:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b2 ( 
 .IN( CLK ),
 .OUT( CLK1 ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b1 ( 
 .IN( CLK2 ),
 .OUT( CLK3 ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b3 ( 
 .IN( CLK1 ),
 .OUT( CLK2 ),
 .VDD( VDD ),
 .VSS( VSS )
);


REGS
#(
.nbits ( 1 )
)
R1 ( 
 .IN( R_1 ),
 .INIT( INIT ),
 .QP( R_2 ),
 .SET( VSS ),
 .CLK( CLK1 ),
 .QN( R2N ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_INV2
i1 ( 
 .IN( R0_[17] ),
 .OUT( R0N_[17] )
);


MLTPLY_FINE2
#(
.nbits ( 16 )
)
fine_mltply ( 
 .k( R3_[7:0] ),
 .IN( COS[15:0] ),
 .OUT( FINE[7:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


REGS
#(
.nbits ( 8 )
)
R3 ( 
 .IN( CMPL0_[7:0] ),
 .INIT( INIT ),
 .QP( R3_[7:0] ),
 .SET( {VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS} ),
 .CLK( CLK2 ),
 .QN( R3N[7:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);

// subcirc //
endmodule
