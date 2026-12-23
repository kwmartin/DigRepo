`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_DUR_4X2 #( parameter circuit = "sync") (U,D,R,CLK,QP,QN,VDD,VSS);
  input U,D,R,CLK,VDD,VSS;
  output QP,QN;

  // D flip-flop with update enable U and reset; ungated twin of DG_DEUR_4X2.
  // On the falling edge of CLK: Q <= U ? D : Q (U = 0 holds); R (high) forces Q = 0.
  // CLKB, the internal clock, follows CLK on every edge; STATE is the
  // stored value; L0_IN is the next value.
  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CLK, U, D, R *> QP, QN) = (`JKDUR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (U ? D : STATE);

  initial
    begin
      STATE = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(CLK or posedge R)
    begin
      CLKB <= CLK;          // the clock buffer runs through INIT and reset too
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
          if (!CLK)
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
