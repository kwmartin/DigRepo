`include "TECH_DIG.inc"

`timescale 1ps/1fs
module CLOCK_SLCT #(
  parameter circuit = "sync"
) ( FSTP,FSTN,
          E0P,E0N,
          SAP,SAN,
          SBP,SBN,
          AP,AN,
          BP,BN,
          OP,ON,
          VDD,VSS);

  input FSTP,FSTN,
      E0P,E0N,
      SAP,SAN,
      SBP,SBN,
      AP,AN,
      BP,BN,
      VDD,VSS;
  output OP,ON;
  wire OP, ON;

  reg OUT;

  specify
      ( FSTP,FSTN,
        E0P,E0N,
        SAP,SAN,
        SBP,SBN,
        AP,AN,
        BP,BN
        *> OP,OP) = (`DLY_CLK_SLCT*`DLY_MLTPLY);
  endspecify

  always @( FSTP,FSTN,
        E0P,E0N,
        SAP,SAN,
        SBP,SBN,
        AP,AN,
        BP,BN
        )

    begin
      if (SAP & ~SBP) OUT <= AP;
      if (SBP & ~SAP & ~E0P) OUT <= BP;
      if (E0P & ~FSTP) OUT <= 1'B0;
    end

  assign OP = OUT;
  assign ON = ~OP;
endmodule
