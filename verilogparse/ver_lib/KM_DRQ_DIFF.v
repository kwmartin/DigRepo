`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_DRQ_DIFF (DP, DN, R,CP,CN,ROP,RON,QOP,QON,VDD,VSS);
  input DP, DN, R,CP,CN,VDD,VSS;
  output ROP,RON,QOP,QON;
  reg RP,RN,QP,QN;

  assign ROP = RP;
  assign RON = RN;
  assign QOP = QP;
  assign QON = QN;

  specify 
    (DP,DN,R,CP,CN *> ROP,RON,QOP,QON) = (`DVD2_C2Q*`DLY_MLTPLY);
  endspecify

  initial // CLOCK GENERATOR
    begin
    RP = 0;
    RN = 1;
    QP = 0;
    QN = 1;
    end

  always @(posedge CP or R)
    begin
    if (R)
      begin
        RP <= 0;
      RN <= 1;
      QP <= 0;
      QN <=1;
      end
    else
      begin
      RP <= DP;
      RN <= DN;
        end
    end

   always @(negedge CP)
    begin
    if (R)
      begin
        RP <= 0;
      RN <= 1;
      QP <= 0;
      QN <=1;
      end
    else
      begin
      QP <= RP;
      QN <= RN;
        end
    end

endmodule
