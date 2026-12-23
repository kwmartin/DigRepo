`include "TECH_DIG.inc"

`timescale 1ps/1fs

module DG_LTCHSN_6X1 #( parameter circuit = "sync") (D,SN,INIT,INITN,CP,CN,QP,VDD,VSS);
  input D,SN,INIT,INITN,CP,CN;
  output QP;
  input VDD,VSS;

  // Transparent while CP & ~CN; INIT loads ~SN at once. Delays are (rise,
  // fall) of QP, chosen by the new value (TECH_DIG.inc, from SPICE): D -> QP
  // while transparent: L5_D2Q; CP opening -> QP: L5_C2Q. INIT -> QP is not
  // yet characterized: L5_C2Q is used for it.
  reg STR;
  initial
    begin
      STR = 0;
    end

  always @(INIT)
    begin
      STR <= #((~SN ? `L5_C2Q_R : `L5_C2Q_F)*`DLY_MLTPLY) ~SN;
    end

  always @(D)
    begin
      if (INIT)
        STR <= #((~SN ? `L5_C2Q_R : `L5_C2Q_F)*`DLY_MLTPLY) ~SN;
      else
        if (CP & ~CN)
          STR <= #((D ? `L5_D2Q_R : `L5_D2Q_F)*`DLY_MLTPLY) D;
    end

  always @(CP or CN)
    begin
      if (INIT)
        STR <= #((~SN ? `L5_C2Q_R : `L5_C2Q_F)*`DLY_MLTPLY) ~SN;
      else
        if (CP & ~CN)
          STR <= #((D ? `L5_C2Q_R : `L5_C2Q_F)*`DLY_MLTPLY) D;
    end

  assign QP = STR;

endmodule
