// expanding   symbol:  sym/Sine.sym # of pins=9
// sym_path: /home/martin/.xschem/dig_lib/sym/Sine.sym
// sch_path: /home/martin/.xschem/dig_lib/sym/Sine.sch
// `timescale 1ps / 1fs
module Sine
(
  input wire [15:0] R0_,
  input wire [11:0] R1_SET,
  input wire R2_SET,
  input wire [11:0] R4_SET,
  input wire INIT,
  input wire CLK,
  input wire VDD,
  input wire VSS,
  output wire [11:0] O_
);
wire [11:0] ADDR3_ ;
wire [11:0] R5_ ;
wire CLK1 ;
wire CLK2 ;
wire CLK3 ;
wire [11:0] R5N ;
wire R1N ;
wire R2N ;
wire [15:15] R0N_ ;
wire R_1 ;
wire R_2 ;
wire [11:0] CMPL0_ ;
wire [11:0] OUTN ;
wire G2 ;
wire G3 ;
wire P2 ;
wire P3 ;
wire [11:0] ROM0_ ;
wire [11:0] CMPL1_ ;
wire [11:0] ADDR2_ ;
wire CO2 ;
wire CO3 ;
wire [3:0] ROM1_ ;


ADDR
#(
.nbits ( 12 ) ,
.circuit ( "async" )
)
ADDR2 ( 
 .A( ROM0_[11:0] ),
 .B( {VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,ROM1_[3:0]} ),
 .CI( VSS ),
 .CO( CO2 ),
 .G( G2 ),
 .P( P2 ),
 .S( ADDR2_[11:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


REGS
#(
.nbits ( 1 ) ,
.circuit ( "sync" )
)
R0 ( 
 .IN( R0_[15] ),
 .INIT( INIT ),
 .QP( R_1 ),
 .SET( R2SET ),
 .CLK( CLK2 ),
 .QN( R1N ),
 .VDD( VDD ),
 .VSS( VSS )
);


ROM
#(
.naddr ( 8 ) ,
.ndata ( 12 ) ,
.depth ( 256 ) ,
.datfile ( "rom0.mem" ) ,
.circuit ( "async" )
)
ROM0 ( 
 .ADDR( CMPL0_[11:4] ),
 .INIT( INIT ),
 .CLK( CLK3 ),
 .DATA( ROM0_[11:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


ROM
#(
.naddr ( 8 ) ,
.ndata ( 4 ) ,
.depth ( 256 ) ,
.datfile ( "rom1.mem" ) ,
.circuit ( "async" )
)
ROM1 ( 
 .ADDR( {CMPL0_[11:8],CMPL0_[3:0]} ),
 .INIT( INIT ),
 .CLK( CLK3 ),
 .DATA( ROM1_[3:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


REGS
#(
.nbits ( 12 ) ,
.circuit ( "sync" )
)
R5 ( 
 .IN( CMPL1_[11:0] ),
 .INIT( INIT ),
 .QP( R5_[11:0] ),
 .SET( R5SET[11:0] ),
 .CLK( CLK ),
 .QN( R5N[11:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


ADDR
#(
.nbits ( 12 ) ,
.circuit ( "async" )
)
ADDR3 ( 
 .A( R5_[11:0] ),
 .B( {VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS} ),
 .CI( R_1 ),
 .CO( CO3 ),
 .G( G3 ),
 .P( P3 ),
 .S( ADDR3_[11:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


REGS
#(
.nbits ( 12 ) ,
.circuit ( "sync" )
)
R6 ( 
 .IN( ADDR3_[11:0] ),
 .INIT( INIT ),
 .QP( OUT[11:0] ),
 .SET( {VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS} ),
 .CLK( CLK ),
 .QN( OUTN[11:0] ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
#(
.circuit ( "async" )
)
b1 ( 
 .IN( CLK ),
 .OUT( CLK1 ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
#(
.circuit ( "async" )
)
b3 ( 
 .IN( CLK2 ),
 .OUT( CLK3 ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_BUF2_1X1
#(
.circuit ( "async" )
)
b2 ( 
 .IN( CLK1 ),
 .OUT( CLK2 ),
 .VDD( VDD ),
 .VSS( VSS )
);


REGS
#(
.nbits ( 1 ) ,
.circuit ( "sync" )
)
R1 ( 
 .IN( R_1 ),
 .INIT( INIT ),
 .QP( R_2 ),
 .SET( R2SET ),
 .CLK( CLK1 ),
 .QN( R2N ),
 .VDD( VDD ),
 .VSS( VSS )
);


DG_INV2
#(
.circuit ( "async" )
)
i1 ( 
 .A( R0_[15] ),
 .Z( R0N_[15] )
);

// subcirc //
endmodule
