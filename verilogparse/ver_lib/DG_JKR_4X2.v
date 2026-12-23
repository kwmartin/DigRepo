`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_JKR_4X2 #( parameter circuit = "sync") (J,K,R,CP,QP,QN,VDD,VSS);
  input J,K,R,CP,VDD,VSS;
  output QP,QN;

  // JK flip-flop with reset; ungated twin of DG_JKER_4X2 (to design).
  // On the falling edge of CP: Q <= Q ? ~K : J; R (high) forces Q = 0.
  // CLKB, the internal clock, follows CP on every edge; STATE is the
  // stored value; L0_IN is the next value.
  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CP, J, K, R *> QP, QN) = (`JKR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = STATE ? ~K : J;

  initial
    begin
      STATE = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(CP or posedge R)
    begin
      CLKB <= CP;          // the clock buffer runs through INIT and reset too
      if ($time < `INIT_TIME)
        begin
          STATE <= 0;
        end
      else
        begin
        if (R)
          begin
            STATE <= 0;
          end
        else
          begin
          if (!CP)
            begin
            if (STATE != L0_IN)
              begin
                chngs = chngs + 1;
                STATE <= L0_IN;
              end
            end
          end
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule
