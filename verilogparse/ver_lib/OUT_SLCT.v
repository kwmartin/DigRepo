`include "TECH_DIG.inc"

`timescale 1ps/1fs
module OUT_SLCT #(
  parameter circuit = "async"
) ( D1P,D1N,D2P,D2N,
          S0P,S0N,S1P,S1N,S2P,S2N,
          OP,ON,
          VDD,VSS);

  input D1P,D1N,D2P,D2N,
      S0P,S0N,S1P,S1N,S2P,S2N,
      VDD,VSS;
  output OP,ON;
  wire OP, ON;

  reg OUT;

  specify
      ( D1P,D1N,D2P,D2N,
        S0P,S0N,S1P,S1N,S2P,S2N
        *> OP,OP) = (`DLY_CLK_SLCT*`DLY_MLTPLY);
  endspecify

  always @( D1P,D1N,D2P,D2N,
        S0P,S0N,S1P,S1N,S2P,S2N
        )

    begin
      if (S1P & ~S0P & ~S2P) OUT <= D1P;
      if (S2P & ~S0P & ~S1P) OUT <= D2P;
      if (S0P) OUT <= 1'B0;
      if (~S0P & ~S1P & ~S2P) OUT <= 1'B1;
    end

  assign OP = OUT;
  assign ON = ~OP;
endmodule
