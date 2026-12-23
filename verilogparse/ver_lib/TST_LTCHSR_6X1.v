`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_LTCHSR_6X1.sch

module TST_LTCHSR_6X1 #(
  parameter circuit = "subcirc"
)
(
  output wire QP,
  input wire VDD,VSS,
  input wire D,
  input wire SN,
  input wire INIT,
  input wire CLK
);
wire QP_L ;
wire CN ;
wire CP ;
wire IN ;
wire IP ;

DG_LTCHSN_6X1 #( .circuit( "sync" ) )  FF (  D  ,  SN  ,   IP, IN    ,   CP, CN    ,  QP  ,   { VDD,VSS}    );
DG_SNGL2DIFF_1X2 #( .circuit( "async" ) )  S2D (  CLK  ,  CP  ,  CN  ,   { VDD,VSS}    );
DG_SNGL2DIFF_1X2 #( .circuit( "async" ) )  S2D_INIT (  INIT  ,  IP  ,  IN  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV_IDL100 (  QP  ,  QP_L  ,   { VDD,VSS}    );
CAP #( .circuit( "async" ), .value( "5F" ) )  CLD1 (  QP_L  ,  VSS  );
endmodule