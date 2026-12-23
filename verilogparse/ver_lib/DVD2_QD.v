`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DVD2_QD #(
  parameter circuit = "sync"
) (CP,CN,ROP,RON,QOP,QON,VDD,VSS);
  input CP,CN,VDD,VSS;
  output ROP,RON,QOP,QON;
  reg RP,RN,QP,QN;

  assign ROP = RP;
  assign RON = RN;
  assign QOP = QP;
  assign QON = QN;

  specify 
    (CP,CN *> ROP,RON,QOP,QON) = (`DVD2_C2Q*`DLY_MLTPLY);
  endspecify

  initial // CLOCK GENERATOR
    begin
    RP = 0;
    RN = 1;
    QP = 0;
    QN = 1;
    end

  always @(posedge CP)
    begin
    QP <= RP;
    QN <= RN;
    end

   always @(negedge CP)
    begin
    RP <= ~RP;
    RN <= ~RN;
    end

endmodule
