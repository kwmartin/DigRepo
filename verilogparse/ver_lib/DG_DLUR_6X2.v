`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_DLUR_6X2 # ( parameter circuit = "sync") (U, L, LI, D, R, CP, QP, QN, VDD, VSS);
  input U, L, LI, D, R, CP, VDD, VSS;
  output QP, QN;

  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (U, L, LI, D, R, CP *> QP, QN) = (`DLUR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (U ? (L ? LI : D) : STATE);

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
