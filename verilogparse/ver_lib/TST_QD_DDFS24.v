`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_QD_DDFS24.sch

module TST_QD_DDFS24 #(
  parameter circuit = "subcirc"
)
(
  output wire CLK_6,
  output wire [20:0] DATA,
  output wire [20:0] DATB,
  input wire CLK,
  input wire [33:0] FRQ,
  input wire INIT,
  input wire VDD,VSS
);
wire [20:0] SIN ;
wire [20:0] COS ;
wire CLK_1 ;
wire CLK_2 ;
wire CLK_3 ;
wire CLK_4 ;
wire CLK_5 ;

DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0 (  CLK  ,  CLK_1  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_1 (  CLK_5  ,  CLK_6  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_2 (  CLK_4  ,  CLK_5  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_3 (  CLK_2  ,  CLK_3  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_4 (  CLK_1  ,  CLK_2  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_5 (  CLK_3  ,  CLK_4  ,   { VDD,VSS}    );
OUT_BUS21 #( .circuit( "sync" ) )  RL_BS (  COS[20:0]   ,  DATA[20:0]   ,  CLK_4  ,   { VDD,VSS}    );
OUT_BUS21 #( .circuit( "sync" ) )  QD_BS (  SIN[20:0]   ,  DATB[20:0]   ,  CLK_4  ,   { VDD,VSS}    );
CONCAT20 #( .circuit( "sync" ) )  SN (  SIN[20:1]   ,  CLK  );
CONCAT20 #( .circuit( "sync" ) )  CS (  COS[20:1]   ,  CLK  );
KM_QD_DDFS6B #( .circuit( "async" ) )  QD_DDFS (   { CLK_1,CLK_2,CLK_3,CLK_4}    ,  COS[20:0]   ,  FRQ[33:0]   ,  INIT  ,  SIN[20:0]   ,   { VDD,VSS}    );
endmodule