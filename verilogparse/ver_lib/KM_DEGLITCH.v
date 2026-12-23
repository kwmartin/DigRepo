`include "TECH_DIG.inc"

`timescale 1ps/1fs
module KM_DEGLITCH #(
  parameter circuit = "async"
) (RIP,RIN,QIP,QIN,RP,RN,QP,QN,VDD,VSS);
  input RIP,RIN,QIP,QIN,VDD,VSS;
  output RP,RN,QP,QN;

  reg RSTATE, QSTATE;

  specify
    (RIP, RIN, QIP, QIP *> RP, RN, QP, QN) = (`DEGLITCH_BFR*`DLY_MLTPLY);
  endspecify

  initial begin
    RSTATE = 0;
    QSTATE = 0;
  end

  always @(RIP, RIN, QIP, QIN)
    begin
    if ($time < `INIT_TIME)
      begin
      RSTATE = 0;
      QSTATE = 0;
      end
    else
      begin
      if (RIP & QIN) RSTATE <= 1;
      if (RIN & QIP) RSTATE <= 0;
      if (QIP & RIP) QSTATE <= 1;
      if (QIN & RIN) QSTATE <= 0;
      end
    end

  assign RP = RSTATE;
  assign RN = ~RSTATE;
  assign QP = QSTATE;
  assign QN = ~QSTATE;

endmodule
