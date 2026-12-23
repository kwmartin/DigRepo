`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_LTCHS_4X1 #( parameter circuit = "sync") (D,S,CP,CN,QP,VDD,VSS);
  input D,S,CP,CN;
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
          if (CP & ~CN)
            STR <= #(`L3_C2Q*`DLY_MLTPLY) D;
        end
    end

  always @(D or CP or CN)
    begin
      if (S)
        begin
          STR <= #(`L2_C2Q*`DLY_MLTPLY) 1;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(`L3_C2Q*`DLY_MLTPLY) D;
        end
    end

  assign QP = STR;

endmodule
