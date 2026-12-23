`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom16_lib/sch/WRD24_539B14.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom16_lib/sym/WRD24_539B14.sym

module WRD24_539B14
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  output wire [23:0] OUT,
  input wire VDD,VSS
);
DG_TIHI #( .circuit( "async" ) )  TI9 (  OUT[9]  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TI8 (  OUT[8]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TI7 (  OUT[7]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TI6 (  OUT[6]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TI5 (  OUT[5]  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TI4 (  OUT[4]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TI3 (  OUT[3]  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TI2 (  OUT[2]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TI1 (  OUT[1]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TI0 (  OUT[0]  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TI11 (  OUT[11]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TI10 (  OUT[10]  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TI12 (  OUT[12]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TI13 (  OUT[13]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TI14 (  OUT[14]  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TI15 (  OUT[15]  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TI16 (  OUT[16]  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TI17 (  OUT[17]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TI18 (  OUT[18]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TI19 (  OUT[19]  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TI20 (  OUT[20]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TI21 (  OUT[21]  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TI22 (  OUT[22]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TI23 (  OUT[23]  ,   { VDD,VSS}    );
endmodule