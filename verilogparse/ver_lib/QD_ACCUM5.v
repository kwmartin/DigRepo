`include "TECH_DIG.inc"

`timescale 1ps / 1fs
module QD_ACCUM5
#(
  parameter circuit = "subcirc"
)
(
  input wire [33:0] FRQ,
  input wire INIT,
  input wire CLK,
  input wire VDD,
  input wire VSS,
  output wire [17:0] RL_,
  output wire [17:0] QD_
);
wire [17:0] ADDR0R ;
wire CLKB ;
wire CLKN ;
wire [16:0] R1NR ;
wire PR0 ;
wire PR1 ;
wire [16:0] R1R ;
wire [17:0] RLN_ ;
wire [15:0] ADDR1R ;
wire C0R ;
wire C1R ;
wire net1 ;
wire GR0 ;
wire GR1 ;


ADDR
#(
.nbits ( 18 )
)
ADDR0 ( 
 .A( FRQ[33:16] ),
 .B( RL_[17:0] ),
 .CI( R1R[16] ),
 .CO( C0R ),
 .G( GR0 ),
 .P( PR0 ),
 .S( ADDR0R[17:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


REGS
#(
.nbits ( 18 )
)
RR0 ( 
 .IN( ADDR0R[17:0] ),
 .INIT( INIT ),
 .QP( RL_[17:0] ),
 .SET( {VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS} ),
 .CLK( CLK ),
 .QN( RLN_[17:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


ADDR
#(
.nbits ( 16 )
)
ADDR1 ( 
 .A( FRQ[15:0] ),
 .B( R1R[15:0] ),
 .CI( VSS ),
 .CO( C1R ),
 .G( GR1 ),
 .P( PR1 ),
 .S( ADDR1R[15:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


REGS
#(
.nbits ( 17 )
)
RR1 ( 
 .IN( {C1R,ADDR1R[15:0]} ),
 .INIT( INIT ),
 .QP( R1R[16:0] ),
 .SET( {VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS} ),
 .CLK( CLK ),
 .QN( R1NR[16:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_INV2
#(
.circuit ( "async" ) ,
.VCCPIN ( VDD ) ,
.VSSPIN ( VSS )
)
inv1 ( 
 .IN( CLK ),
 .OUT( CLKN )
);


DG_INV2
#(
.circuit ( "async" ) ,
.VCCPIN ( VDD ) ,
.VSSPIN ( VSS )
)
inv2 ( 
 .IN( CLKN ),
 .OUT( CLKB )
);

DG_EXOR1_2X1 #(  "async"  )  exor1 (  RL_[17]  ,  RL_[16]  ,  net1  , VDD , VSS );

DG_INV2
#(
.circuit ( "async" ) ,
.VCCPIN ( VDD ) ,
.VSSPIN ( VSS )
)
inv3 ( 
 .IN( net1 ),
 .OUT( QD_[17] )
);


DG_INV2
#(
.circuit ( "async" ) ,
.VCCPIN ( VDD ) ,
.VSSPIN ( VSS )
)
inv4 ( 
 .IN( RL_[16] ),
 .OUT( QD_[16] )
);


DG_BUF2_1X1
b1_15 ( 
 .IN( RL_[15] ),
 .OUT( QD_[15] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b1_14 ( 
 .IN( RL_[14] ),
 .OUT( QD_[14] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b1_13 ( 
 .IN( RL_[13] ),
 .OUT( QD_[13] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b1_12 ( 
 .IN( RL_[12] ),
 .OUT( QD_[12] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b1_11 ( 
 .IN( RL_[11] ),
 .OUT( QD_[11] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b1_10 ( 
 .IN( RL_[10] ),
 .OUT( QD_[10] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b1_9 ( 
 .IN( RL_[9] ),
 .OUT( QD_[9] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b1_8 ( 
 .IN( RL_[8] ),
 .OUT( QD_[8] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b1_7 ( 
 .IN( RL_[7] ),
 .OUT( QD_[7] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b1_6 ( 
 .IN( RL_[6] ),
 .OUT( QD_[6] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b1_5 ( 
 .IN( RL_[5] ),
 .OUT( QD_[5] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b1_4 ( 
 .IN( RL_[4] ),
 .OUT( QD_[4] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b1_3 ( 
 .IN( RL_[3] ),
 .OUT( QD_[3] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b1_2 ( 
 .IN( RL_[2] ),
 .OUT( QD_[2] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b1_1 ( 
 .IN( RL_[1] ),
 .OUT( QD_[1] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
b1_0 ( 
 .IN( RL_[0] ),
 .OUT( QD_[0] ),
 .VDD( VDD ),
 .VSS( VSS )
);

// subcirc //
endmodule
