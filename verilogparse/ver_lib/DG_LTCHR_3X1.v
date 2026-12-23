`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_LTCHR_3X1 #( parameter circuit = "sync") (D,R,CLK,QP,VDD,VSS);
  input D,R,CLK;
  output QP;
  input VDD,VSS;

  reg STR;

  initial
    begin
      STR = 0;
    end

  always @(R)
    begin
      if (R)
        begin
          STR <= #(`L2_C2Q*`DLY_MLTPLY) 0;
        end
      else
        begin
          if (CLK)
            STR <= #(`L2_C2Q*`DLY_MLTPLY) D;
        end
    end

  always @(D or CLK)
    begin
      if (R)
        begin
          STR <= #(`L2_C2Q*`DLY_MLTPLY) 0;
        end
      else
        begin
          if (CLK)
            STR <= #(`L2_C2Q*`DLY_MLTPLY) D;
        end
    end

  assign QP = STR;

endmodule
