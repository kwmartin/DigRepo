`include "TECH_DIG.inc"

`timescale 1ps/1fs
module CLK_SLCT3 #(
  parameter circuit = "sync"
) (  D1P,D1N,D2P,D2N,
          S1P,S1N,S2P,S2N,
          OP,ON,
          VDD,VSS);

  input D1P,D1N,D2P,D2N,
      S1P,S1N,S2P,S2N,
      VDD,VSS;
  output OP,ON;
  wire OP, ON;

  reg OUT;

  specify
      ( D1P,D1N,D2P,D2N,
        S1P,S1N,S2P,S2N
        *> OP,OP) = (`DLY_CLK_SLCT*`DLY_MLTPLY);
  endspecify

  always @( D1P,D1N,D2P,D2N,
        S1P,S1N,S2P,S2N
        )

    begin
      if (S1P & ~S2P) OUT <= D1P;
      if (S2P & ~S1P) OUT <= D2P;
    end

  assign OP = OUT;
  assign ON = ~OP;
endmodule
