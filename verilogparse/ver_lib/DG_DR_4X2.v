`include "TECH_DIG.inc"

module DG_DR_4X2 #( parameter circuit = "sync") (D,R,CP,CN,QP,QN,VDD,VSS);
  input D,R,CP,CN,VDD,VSS;
  output QP,QN;

  // D flip-flop with reset, differential clock CP/CN; ungated twin of DG_DER_4X2.
  // On the falling edge of CP: Q <= D (CN is CP's complement); R (high) forces Q = 0.
  // CLKB, the internal clock, follows CP on every edge; STATE is the
  // stored value; L0_IN is the next value.
  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CP, CN, D, R *> QP, QN) = (`DR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = D;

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
