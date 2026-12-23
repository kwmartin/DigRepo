`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_TDR_6X2 #( parameter circuit = "sync") (L,D,T,R,CP,CN,QP,QN,VDD,VSS);
  input L,D,T,R,CP,CN,VDD,VSS;
  output QP,QN;

  reg STATE;
  integer chngs;

  specify
    (CP, CN, L, D, T, R *> QP, QN) = (`TDR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = 0;
      chngs = 0;
    end

  always @(CP or posedge R)
    begin
      if ($time < `INIT_TIME)
        begin
          STATE = 0;
        end
      else
        if (R)
          begin
            STATE <= 0;
          end
        else
          begin
          if (!CP)
            begin
            if ((L ? D : (T?QN:QP)) != QP)
              begin
                chngs = chngs + 1;
                STATE <= L ? D : (T?QN:QP);
              end
            end
          end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule
