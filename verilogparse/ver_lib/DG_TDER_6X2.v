`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_TDER_6X2 #(parameter circuit = "sync") (L, LI, T, R, CP, CN,
                                                   QP, QN, VDD, VSS);
  input L, LI, T, R, CP, CN, VDD, VSS;
  output QP, QN;
  wire QP, QN;

  // Self-clock-gated loadable toggle flip-flop with reset; ungated twin
  // DG_TDR_6X2 (LI = its D). ENBL compares the next value L0_IN with STATE
  // continuously, as the circuit's EXOR does; CLKB = CP & ENBL; STATE takes
  // L0_IN on the falling edge of CP.
  reg ENBL;
  reg CLKB;
  reg STATE;
  integer chngs;
  wire L0_IN;

  specify
    (CP, CN, L, LI, T, R *> QP, QN) = (`TDR_C2Q * `DLY_MLTPLY);
  endspecify

  assign L0_IN = (L ? LI : (T ? ~STATE : STATE));

  initial begin
    ENBL  = 0;
    CLKB = 0;
    STATE = 0;
    chngs = 0;
  end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CP or ENBL)
    CLKB <= CP & ENBL;

  always @(negedge CP or posedge R) begin
    if ($time < `INIT_TIME)
      STATE <= 0;
    else if (R)
      STATE <= 0;
    else if (ENBL) begin
      chngs = chngs + 1;
      STATE <= L0_IN;
    end
  end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule
