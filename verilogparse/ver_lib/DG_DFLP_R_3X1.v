`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_DFLP_R_3X1 #( parameter circuit = "sync") (D,R,CP,CN,QP,QN,VDD,VSS);
  input D,R,CP,CN,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    if (R)
      begin
        QP <= #(20 * `DLY_MLTPLY) 0;
        QN <= #(20 * `DLY_MLTPLY) 1;
      end
    else
      begin
        QP <= #(75 * `DLY_MLTPLY) D; // NON-BLOCKING assignMENT OCCUR SIMULTANEOUSLY
        QN <= #(75 * `DLY_MLTPLY) ~D;
      end

endmodule
