`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_LTCHSN_4X1 #( parameter circuit = "sync") (D,SN,CP,CN,QP,VDD,VSS);
  input D,SN,CP,CN;
  output QP;
  input VDD,VSS;

  // Transparent while CP & ~CN; SN low forces QP = 1 at once. Delays are
  // (rise, fall) of QP, chosen by the new value (TECH_DIG.inc, from SPICE):
  // D -> QP while transparent: L4_D2Q; CP opening -> QP: L4_C2Q.
  // SN -> QP is not yet characterized: L4_C2Q_R is used for it.
  reg STR;
  wire S_N;
  assign S_N = SN;

  initial
    begin
      STR = 1;
    end

  always @(S_N)
    begin
      if (~S_N)
        STR <= #(`L4_C2Q_R*`DLY_MLTPLY) 1;
      else
        if (CP & ~CN)
          STR <= #((D ? `L4_C2Q_R : `L4_C2Q_F)*`DLY_MLTPLY) D;
    end

  always @(D)
    begin
      if (~S_N)
        STR <= #(`L4_C2Q_R*`DLY_MLTPLY) 1;
      else
        if (CP & ~CN)
          STR <= #((D ? `L4_D2Q_R : `L4_D2Q_F)*`DLY_MLTPLY) D;
    end

  always @(CP or CN)
    begin
      if (~S_N)
        STR <= #(`L4_C2Q_R*`DLY_MLTPLY) 1;
      else
        if (CP & ~CN)
          STR <= #((D ? `L4_C2Q_R : `L4_C2Q_F)*`DLY_MLTPLY) D;
    end

  assign QP = STR;

endmodule
