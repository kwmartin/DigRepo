`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_DUX_5X2 # ( parameter circuit = "sync") (U, D, INIT, D0, CLK, QP, QN, VDD, VSS);
  input U, D, INIT, D0, CLK, VDD, VSS;
  output QP, QN;

  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (U, D, INIT, D0, CLK *> QP, QN) = (`DLUR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (U ? D : STATE);

  initial begin
    STATE = 0;
    CLKB = 0;
    chngs = 0;
  end

  always @(CLK or posedge INIT)
    begin
      CLKB <= CLK;          // the clock buffer runs through INIT and reset too
      if ($time < `INIT_TIME)
        STATE <= D0;
      else if (INIT)
        STATE <= D0;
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

  assign QP = STATE;
  assign QN = ~STATE;
endmodule
