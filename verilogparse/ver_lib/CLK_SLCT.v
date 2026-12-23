`include "TECH_DIG.inc"

`timescale 1ps/1fs
module CLK_SLCT (D1P,D1N,D2P,D2N,D3P,D3N,
          S1P,S1N,S2P,S2N,S3P,S3N,
          RP,RN,
          OP,ON,
          VDD,VSS);

  input D1P,D1N,D2P,D2N,D3P,D3N,
      S1P,S1N,S2P,S2N,S3P,S3N,
      RP,RN,
      VDD,VSS;
  output OP,ON;
  wire OP, ON;

  reg OUT;

  specify
        (D1P,D1N,D2P,D2N,D3P,D3N,
        S1P,S1N,S2P,S2N,S3P,S3N,
        RP,RN *> OP,OP) = (`DLY_CLK_SLCT*`DLY_MLTPLY);
  endspecify

  always @(D1P,D1N,D2P,D2N,D3P,D3N,
        S1P,S1N,S2P,S2N,S3P,S3N,
        RP,RN)

    begin
      if (S1P & ~S2P & ~S3P & ~RP) OUT <= D1P;
      if (S2P & ~S1P & ~S3P & ~RP) OUT <= D2P;
      if (S3P & ~S1P & ~S2P & ~RP) OUT <= D3P;
      if (RP) OUT <= 1'B0;
    end

  assign OP = OUT;
  assign ON = ~OP;
endmodule
