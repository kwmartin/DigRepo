`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_LTCHSN_5X1 #( parameter circuit = "sync") (D,SN,INIT,CP,CN,QP,VDD,VSS);
  input D,SN,INIT,CP,CN;
  output QP;
  input VDD,VSS;
  reg STR;

  initial
    begin
      STR = 0;
    end

  always @(INIT)
    begin
      STR <= #(`L6_C2Q*`DLY_MLTPLY) ~SN;
    end

  // always @(D or CP or CN or posedge INIT)
  always @(D or CP or CN or INIT)
    begin
      if (INIT)
        begin
          STR <= #(`L6_C2Q*`DLY_MLTPLY) ~SN;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(`L6_C2Q*`DLY_MLTPLY) D;
        end
    end

  assign QP = STR;

endmodule
