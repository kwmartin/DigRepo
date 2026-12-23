`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CORDIC_R16.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_CORDIC_R16.sym

module TST_CORDIC_R16
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [12:0] ZP,
  input wire REV,
  input wire INVX,
  input wire INVY,
  input wire [19:0] X0,
  input wire [19:0] Y0,
  input wire INIT,
  input wire CLK,
  output wire [23:0] DATA_0,
  output wire [23:0] DATA_1,
  input wire VDD,VSS
);
wire [20:0] Y ;
wire [20:0] X ;
wire Z ;

CORDIC_R16 #( .circuit( "async" ) )  DUT (  ZP[12:0]   ,  REV  ,  INVX  ,  INVY  ,  X0[19:0]   ,  Y0[19:0]   ,  INIT  ,  CLK  ,  X[20:0]   ,  Y[20:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CORDIC_R16_0.dat" ), .circuit( "sync" ) )  BS24_0 (   { X[20],X[20],X[20],X[20],X[19],X[18],X[17],X[16],X[15],X[14],X[13],X[12],X[11],X[10],X[9],X[8],X[7],X[6],X[5],X[4],X[3],X[2],X[1],X[0]}    ,  DATA_0[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CORDIC_R16_1.dat" ), .circuit( "sync" ) )  BS24_1 (   { Y[20],Y[20],Y[20],Y[20],Y[19],Y[18],Y[17],Y[16],Y[15],Y[14],Y[13],Y[12],Y[11],Y[10],Y[9],Y[8],Y[7],Y[6],Y[5],Y[4],Y[3],Y[2],Y[1],Y[0]}    ,  DATA_1[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule