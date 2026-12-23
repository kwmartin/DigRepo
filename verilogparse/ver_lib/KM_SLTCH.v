`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_SLTCH #(
  parameter circuit = "sync"
) (D,SN,INIT,CP,CN,QP,QN,VDD,VSS);
  input D,SN,INIT,CP,CN,VDD,VSS;
  output QP,QN;

  reg STR;
  
  assign QN = ~STR;
  assign QP = STR;

  initial begin
      STR = 0;
  end

   always @(INIT)
    begin
      STR <= #(`L7_C2Q*`DLY_MLTPLY) ~SN;
    end

  always @(D or CP or CN or posedge INIT or SN)
    begin
    if (INIT || ~SN)
      begin
      STR <= #(`L7_C2Q*`DLY_MLTPLY) ~SN;
      end
    else
      begin
      if (CP & ~CN) STR <= #(`L7_C2Q*`DLY_MLTPLY) D;
      end
    end

endmodule
