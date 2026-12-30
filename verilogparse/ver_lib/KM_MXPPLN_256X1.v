`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_MXPPLN_256X1.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_MXPPLN_256X1.sym

module KM_MXPPLN_256X1
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [7:0] S,
  input wire [255:0] D,
  input wire INIT,
  input wire CLK,
  output wire OUT,
  input wire VDD,VSS
);
wire [7:4] S_ ;
wire [15:0] DA_ ;
wire [7:4] S__ ;
wire [15:0] DA ;

KM_RG16 #( .circuit( "sync" ) )  REG1 (  DA[15:0]   ,  INIT  ,  CLK  ,  DA_[15:0]   ,   { VDD,VSS}    );
KM_MX_16X1PPLN #( .circuit( "subcirc" ) )  MUX_A7 (  S[3:0]   ,  D[127:112]   ,  INIT  ,  CLK  ,  DA[7]  ,   { VDD,VSS}    );
KM_MX_16X1PPLN #( .circuit( "subcirc" ) )  MUX_A6 (  S[3:0]   ,  D[111:96]   ,  INIT  ,  CLK  ,  DA[6]  ,   { VDD,VSS}    );
KM_MX_16X1PPLN #( .circuit( "subcirc" ) )  MUX_A5 (  S[3:0]   ,  D[95:80]   ,  INIT  ,  CLK  ,  DA[5]  ,   { VDD,VSS}    );
KM_MX_16X1PPLN #( .circuit( "subcirc" ) )  MUX_A4 (  S[3:0]   ,  D[79:64]   ,  INIT  ,  CLK  ,  DA[4]  ,   { VDD,VSS}    );
KM_MX_16X1PPLN #( .circuit( "subcirc" ) )  MUX_A2 (  S[3:0]   ,  D[47:32]   ,  INIT  ,  CLK  ,  DA[2]  ,   { VDD,VSS}    );
KM_MX_16X1PPLN #( .circuit( "subcirc" ) )  MUX_A1 (  S[3:0]   ,  D[31:16]   ,  INIT  ,  CLK  ,  DA[1]  ,   { VDD,VSS}    );
KM_MX_16X1PPLN #( .circuit( "subcirc" ) )  MUX_A15 (  S[3:0]   ,  D[255:240]   ,  INIT  ,  CLK  ,  DA[15]  ,   { VDD,VSS}    );
KM_MX_16X1PPLN #( .circuit( "subcirc" ) )  MUX_A14 (  S[3:0]   ,  D[239:224]   ,  INIT  ,  CLK  ,  DA[14]  ,   { VDD,VSS}    );
KM_MX_16X1PPLN #( .circuit( "subcirc" ) )  MUX_A13 (  S[3:0]   ,  D[223:208]   ,  INIT  ,  CLK  ,  DA[13]  ,   { VDD,VSS}    );
KM_MX_16X1PPLN #( .circuit( "subcirc" ) )  MUX_A12 (  S[3:0]   ,  D[207:192]   ,  INIT  ,  CLK  ,  DA[12]  ,   { VDD,VSS}    );
KM_MX_16X1PPLN #( .circuit( "subcirc" ) )  MUX_A11 (  S[3:0]   ,  D[191:176]   ,  INIT  ,  CLK  ,  DA[11]  ,   { VDD,VSS}    );
KM_MX_16X1PPLN #( .circuit( "subcirc" ) )  MUX_A10 (  S[3:0]   ,  D[175:160]   ,  INIT  ,  CLK  ,  DA[10]  ,   { VDD,VSS}    );
KM_MX_16X1PPLN #( .circuit( "subcirc" ) )  MUX_A9 (  S[3:0]   ,  D[159:144]   ,  INIT  ,  CLK  ,  DA[9]  ,   { VDD,VSS}    );
KM_MX_16X1PPLN #( .circuit( "subcirc" ) )  MUX_A8 (  S[3:0]   ,  D[143:128]   ,  INIT  ,  CLK  ,  DA[8]  ,   { VDD,VSS}    );
KM_MX_16X1PPLN #( .circuit( "subcirc" ) )  MUXB (  S_[7:4]   ,  DA_[15:0]   ,  INIT  ,  CLK  ,  OUT  ,   { VDD,VSS}    );
KM_MX_16X1PPLN #( .circuit( "subcirc" ) )  MUX_A0 (  S[3:0]   ,  D[15:0]   ,  INIT  ,  CLK  ,  DA[0]  ,   { VDD,VSS}    );
KM_MX_16X1PPLN #( .circuit( "subcirc" ) )  MUX_A3 (  S[3:0]   ,  D[63:48]   ,  INIT  ,  CLK  ,  DA[3]  ,   { VDD,VSS}    );
KM_RG4B #( .circuit( "sync" ) )  REG2 (  S[7:4]   ,  INIT  ,  CLK  ,  S__[7:4]   ,   { VDD,VSS}    );
KM_RG4B #( .circuit( "sync" ) )  REG3 (  S__[7:4]   ,  INIT  ,  CLK  ,  S_[7:4]   ,   { VDD,VSS}    );
endmodule