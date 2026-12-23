`include "TECH_DIG.inc"

module DG_DEX_4X2 #( parameter circuit = "sync") (D,INIT,D0,CLK,QP,QN,VDD,VSS);
  input D,INIT,D0,CLK,VDD,VSS;
  output QP,QN;

  // Self-clock-gated D flip-flop with asynchronous load; ungated twin
  // DG_DX_4X2. On the falling edge of CLK: Q <= D; INIT (high) loads D0.
  // ENBL is the EXOR of D and STATE, continuous; CLKB = CLK & ENBL, the
  // gated internal clock. The INIT load is asynchronous and not gated.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;

  specify
    (CLK, D, INIT, D0 *> QP, QN) = (`DX_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = D0;
      ENBL = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(D or STATE)
    ENBL = (D != STATE);

  always @(CLK or ENBL)
    CLKB <= CLK & ENBL;

  always @(negedge CLK or posedge INIT)
    begin
      if ($time < `INIT_TIME || INIT)
        STATE <= D0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= D;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule
