`include "TECH_DIG.inc"

module DG_DLEUX_7X2 # ( parameter circuit = "sync") (U, L, LI, D, INIT, D0, CLK, QP, QN, VDD, VSS);
  input U, L, LI, D, INIT, D0, CLK, VDD, VSS;
  output QP, QN;

  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (U, L, LI, D, INIT, D0, CLK *> QP, QN) = (`DLUR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (U ? (L ? LI : D) : STATE);

  initial begin
    STATE = 0;
    ENBL = 0;
    CLKB = 0;
    chngs = 0;
  end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CLK or ENBL)
    CLKB <= CLK & ENBL;

  always @(negedge CLK or posedge INIT)
    begin
      if ($time < `INIT_TIME)
        STATE <= D0;
      else if (INIT)
        STATE <= D0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;
endmodule
