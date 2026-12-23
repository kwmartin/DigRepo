`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_JKS_4X2 #( parameter circuit = "sync") (J,K,S,CP,QP,QN,VDD,VSS);
  input J,K,S,CP,VDD,VSS;
  output QP,QN;

  // JK flip-flop with set; ungated twin of DG_JKES_4X2.
  // On the falling edge of CP: Q <= Q ? ~K : J; S (high) forces Q = 1.
  // CLKB, the internal clock, follows CP on every edge; STATE is the
  // stored value; L0_IN is the next value. A set cell starts high
  // (STATE = 1), through the INIT phase too.
  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CP, J, K, S *> QP, QN) = (`JKS_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = STATE ? ~K : J;

  initial
    begin
      STATE = 1;
      CLKB = 0;
      chngs = 0;
    end

  always @(CP or posedge S)
    begin
      CLKB <= CP;          // the clock buffer runs through INIT and reset too
      if ($time < `INIT_TIME)
        STATE <= 1;
      else if (S)
        STATE <= 1;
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

  assign QP = STATE;
  assign QN = ~STATE;

endmodule
