`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_LTCHS_3X1 #( parameter circuit = "sync") (D,S,CLK,QP,VDD,VSS);
  input D,S,CLK;
  output QP;
  input VDD,VSS;

  reg STR;

  initial
    begin
      STR = 1;
    end

  always @(S)
    begin
      if (S)
        begin
          STR <= #(`L3_C2Q*`DLY_MLTPLY) 1;
        end
      else
        begin
          if (CLK)
            STR <= #(`L3_C2Q*`DLY_MLTPLY) D;
        end
    end

  always @(D or CLK)
    begin
      if (S)
        begin
          STR <= #(`L2_C2Q*`DLY_MLTPLY) 1;
        end
      else
        begin
          if (CLK)
            STR <= #(`L3_C2Q*`DLY_MLTPLY) D;
        end
    end

  assign QP = STR;

endmodule
