`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_JKDR_6X2 # ( parameter circuit = "sync") (L, D, J, K, R, CP, QP, QN, VDD, VSS);
  input L, D, J, K, R, CP, VDD, VSS;
  output QP, QN;

  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (L, D, J, K, R, CP *> QP, QN) = (`JKDR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (L ? D : (STATE ? ~K : J));

  initial begin
    STATE = 0;
    CLKB = 0;
    chngs = 0;
  end

  always @(CP or posedge R)
    begin
      CLKB <= CP;          // the clock buffer runs through INIT and reset too
      if ($time < `INIT_TIME)
        STATE <= 0;
      else if (R)
        STATE <= 0;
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
