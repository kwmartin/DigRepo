`include "TECH_DIG.inc"

module DG_DFFCP_3X2 #( parameter circuit = "sync") (D, R, CP, QP, QN, VDD, VSS);
  input D,R,CP;
  output QP,QN;
  input VDD,VSS;

  reg QP,QN;

  specify
    (posedge CP *> (QP +: D)) = (`DFFR_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`DFFR_C2Q*`DLY_MLTPLY);
    (R *> QN) = (`DFFR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(posedge CP or negedge R)
    begin
      if ($time < `INIT_TIME)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (~R)
          begin
            QP <= 0;
            QN <= 1;
          end
        else
          begin
            QP <= D;
            QN <= ~D;
          end
    end

endmodule
