`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_TLDR_5X2 #( parameter circuit = "sync") (L,D,T,R,CP,QP,QN,VDD,VSS);
  input L,D,T,R,CP,VDD,VSS;
  output QP,QN;

  // TLDR flip-flop with reset; ungated twin of DG_TLDER_5X2.
  // On the falling edge of CP: Q <= L ? D : (T ? ~STATE : STATE); R (high) forces Q = 0.
  // CLKB, the internal clock, follows CP on every edge; STATE is the
  // stored value; L0_IN is the next value.
  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CP, L, D, T, R *> QP, QN) = (`TLDR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (L ? D : (T ? ~STATE : STATE));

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
