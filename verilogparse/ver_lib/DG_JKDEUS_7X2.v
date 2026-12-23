`include "TECH_DIG.inc"

module DG_JKDEUS_7X2 # ( parameter circuit = "sync") (U, L, D, J, K, S, CP, QP, QN, VDD, VSS);
  input U, L, D, J, K, S, CP, VDD, VSS;
  output QP, QN;

  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (U, L, D, J, K, S, CP *> QP, QN) = (`JKDUS_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (U ? (L ? D : (STATE ? ~K : J)) : STATE);

  initial begin
    STATE = 1;
    ENBL = 0;
    CLKB = 0;
    chngs = 0;
  end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CP or ENBL)
    CLKB <= CP & ENBL;

  always @(negedge CP or posedge S)
    begin
      if ($time < `INIT_TIME)
        STATE <= 1;
      else if (S)
        STATE <= 1;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;
endmodule
