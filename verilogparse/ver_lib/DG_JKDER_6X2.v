`include "TECH_DIG.inc"

module DG_JKDER_6X2 # ( parameter circuit = "sync") (L, D, J, K, R, CP, QP, QN, VDD, VSS);
  input L, D, J, K, R, CP, VDD, VSS;
  output QP, QN;

  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (L, D, J, K, R, CP *> QP, QN) = (`JKDR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (L ? D : (STATE ? ~K : J));

  initial begin
    STATE = 0;
    ENBL = 0;
    CLKB = 0;
    chngs = 0;
  end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CP or ENBL)
    CLKB <= CP & ENBL;

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME)
        STATE <= 0;
      else if (R)
        STATE <= 0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;
endmodule
