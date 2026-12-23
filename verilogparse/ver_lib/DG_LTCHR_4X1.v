`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_LTCHR_4X1 #( parameter circuit = "sync") (D,R,CP,CN,QP,VDD,VSS);
  input D,R,CP,CN;
  output QP;
  input VDD,VSS;

  // Transparent while CP & ~CN; R high forces QP = 0 at once. Delays are
  // (rise, fall) of QP, chosen by the new value (TECH_DIG.inc, from SPICE):
  // D -> QP while transparent: LR4_D2Q; CP opening -> QP: LR4_C2Q. R -> QP is
  // not yet characterized: LR4_C2Q_F is used for it.
  reg STR;

  initial
    begin
      STR = 0;
    end

  always @(R)
    begin
      if (R)
        STR <= #(`LR4_C2Q_F*`DLY_MLTPLY) 0;
      else
        if (CP & ~CN)
          STR <= #((D ? `LR4_C2Q_R : `LR4_C2Q_F)*`DLY_MLTPLY) D;
    end

  always @(D)
    begin
      if (R)
        STR <= #(`LR4_C2Q_F*`DLY_MLTPLY) 0;
      else
        if (CP & ~CN)
          STR <= #((D ? `LR4_D2Q_R : `LR4_D2Q_F)*`DLY_MLTPLY) D;
    end

  always @(CP or CN)
    begin
      if (R)
        STR <= #(`LR4_C2Q_F*`DLY_MLTPLY) 0;
      else
        if (CP & ~CN)
          STR <= #((D ? `LR4_C2Q_R : `LR4_C2Q_F)*`DLY_MLTPLY) D;
    end

  assign QP = STR;

endmodule
