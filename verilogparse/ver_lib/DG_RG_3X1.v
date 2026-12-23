`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_RG_3X1 #( parameter circuit = "sync") (D, R, CLK, QP, VDD, VSS);
  input D,R, CLK;
  output QP;
  reg QP;
  input VDD,VSS;

  reg STATE;
  reg CLKB;
  integer chngs;

  specify
    (negedge CLK *> (QP +: D)) = (`RG_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`RG_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = 0;
      chngs = 0;
    end

  always @(CLK or posedge R)
    begin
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
          CLKB <= CLK;
          if (!CLK)
            begin
            if (STATE != D)
              begin
                chngs = chngs + 1;
                STATE <= D;
              end
            end
          end
        end
    end

  // Procedural QP driver: see DG_REG_3X1 (single-output cells keep STATE
  // and QP as separate dumped signals this way).
  always @(*) QP = STATE;

endmodule
