
`define DLY_MLTPLY 1.0 // CHANGE FOR DIFFERENT TECHNOLOGIES
`define INIT_TIME 200 // THE TIME TO HOLD THE initialVALUES OF FLIP FLOPS TO HELP RESOLVE VALUES

// `include "TECH_DIG.inc"
`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_INV (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  assign #(`INV1 * `DLY_MLTPLY) OUT = ~(IN);

  // not #(`INV1 * `DLY_MLTPLY) (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV1_1X1 (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  assign #(`INV1 * `DLY_MLTPLY) OUT = ~IN;

endmodule

`timescale 1ps/1fs
module DG_INV2_1X1 (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  assign #(`INV2 * `DLY_MLTPLY) OUT = ~IN;

endmodule

`timescale 1ps/1fs
module DG_INV4_1X1 (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  assign #(`INV4 * `DLY_MLTPLY) OUT = ~IN;

endmodule

`timescale 1ps/1fs
module DG_INV6_1X1 (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  assign #(`INV6 * `DLY_MLTPLY) OUT = ~IN;

endmodule

`timescale 1ps/1fs
module DG_INV8_1X1 (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  assign #(`INV8 * `DLY_MLTPLY) OUT = ~IN;

endmodule

`timescale 1ps/1fs
module DG_INV16_1X1 #(
  parameter circuit = "async"
) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  assign #(`INV16 * `DLY_MLTPLY) OUT = ~IN;

endmodule

`timescale 1ps/1fs
module DG_INV20_1X1 #(
  parameter circuit = "async"
) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  assign #(`INV20 * `DLY_MLTPLY) OUT = ~IN;

endmodule

`timescale 1ps/1fs
module DG_BUF1_1X1 (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  assign #(`BUF1 * `DLY_MLTPLY) OUT = IN;

endmodule

`timescale 1ps/1fs
module DG_BUF2_1X1 (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  assign #(`BUF2 * `DLY_MLTPLY) OUT = IN;

endmodule

`timescale 1ps/1fs
module DG_BUF4_1X1 (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  assign #(`BUF4 * `DLY_MLTPLY) OUT = IN;

endmodule

`timescale 1ps/1fs
module DG_BUF6_1X1 (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  assign #(`BUF6 * `DLY_MLTPLY) OUT = IN;

endmodule

`timescale 1ps/1fs
module DG_BUF8_1X1 (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  assign #(`BUF8 * `DLY_MLTPLY) OUT = IN;

endmodule

`timescale 1ps/1fs
module DG_BUF16_1X1 (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  assign #(`BUF16 * `DLY_MLTPLY) OUT = IN;

endmodule

`timescale 1ps/1fs
module DG_BUF20_1X1 (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  assign #(`BUF20 * `DLY_MLTPLY) OUT = IN;

endmodule

`timescale 1ps/1fs
module DG_NAND1_2X1 (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(13.6 * 1.0) OUT = ~(A & B);

endmodule

`timescale 1ps/1fs
module DG_NAND2_2X1 (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(9.6 * 1.0) OUT = ~(A & B);

endmodule

`timescale 1ps/1fs
module DG_NAND1_3X1 (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(14.6 * 1.0) OUT = ~(A & B &C);

endmodule

`timescale 1ps/1fs
module DG_NAND2_3X1 (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(10.7 * 1.0) OUT = ~(A & B &C);

endmodule

`timescale 1ps/1fs
module DG_NAND1_4X1 (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(17.5 * 1.0) OUT = ~(A & B & C & D);

endmodule

`timescale 1ps/1fs
module DG_NAND2_4X1 (A,B,C,D,OUT,VDD,VSS);

  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(17.5 * 1.0) OUT = ~(A & B & C & D);

endmodule

`timescale 1ps/1fs
module DG_AND2_2X1 (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(11.5 * 1.0) OUT = (A & B);

endmodule

`timescale 1ps/1fs
module DG_AND4_2X1 (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(12.1 * 1.0) OUT = (A & B);

endmodule

`timescale 1ps/1fs
module DG_AND2_3X1 (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(16.0 * 1.0) OUT = (A & B & C);

endmodule

`timescale 1ps/1fs
module DG_AND4_3X1 (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(19.6 * 1.0) OUT = (A & B & C);

endmodule

`timescale 1ps/1fs
module DG_AND2_4X1 (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(12.5 * 1.0) OUT = A & B & C & D;

endmodule

`timescale 1ps/1fs
module DG_AND4_4X1 (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(14.1 * 1.0) OUT = A & B & C & D;

endmodule

`timescale 1ps/1fs
module DG_NOR1_2X1 (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(20.8 * 1.0) OUT = ~(A | B);

endmodule

`timescale 1ps/1fs
module DG_NOR2_2X1 (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(12.9 * 1.0) OUT = ~(A | B);

endmodule

`timescale 1ps/1fs
module DG_NOR1_3X1 (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(29.9 * 1.0) OUT = ~(A | B | C);

endmodule

`timescale 1ps/1fs
module DG_OR2_2X1 (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(11.8 * 1.0) OUT = (A | B);

endmodule

`timescale 1ps/1fs
module DG_OR4_2X1 (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(13.4 * 1.0) OUT = (A | B);

endmodule

`timescale 1ps/1fs
module DG_OR2_3X1 (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(15.7 * 1.0) OUT = (A | B | C);

endmodule

`timescale 1ps/1fs
module DG_OR4_3X1 (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(24.6 * 1.0) OUT = (A | B | C);

endmodule

`timescale 1ps/1fs
module DG_EXOR1_2X1 (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(23.0 * 1.0) OUT = A & ~B | ~A & B;

endmodule

`timescale 1ps/1fs
module DG_EXNOR1_2X1 (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(23.3 * 1.0) OUT = A & B | ~A & ~B;

endmodule

`timescale 1ps/1fs
module DG_MX1_3X1 (S,A,B,OUT,VDD,VSS);
  input S,A,B,VDD,VSS;
  output OUT;

  assign #(18.3 * 1.0) OUT = S & A | ~S & B;

endmodule

`timescale 1ps/1fs
module DG_MX2_3X1 (S,A,B,OUT,VDD,VSS);
  input S,A,B,VDD,VSS;
  output OUT;

  assign #(15.9 * 1.0) OUT = S & A | ~S & B;

endmodule

`timescale 1ps/1fs
module DG_MX4_3X1 (S,A,B,OUT,VDD,VSS);
  input S,A,B,VDD,VSS;
  output OUT;

  assign #(19.0 * 1.0) OUT = S & A | ~S & B;

endmodule

`timescale 1ps/1fs
module DG_MXN1_3X1 (S,A,B,OUT,VDD,VSS);
  input S,A,B,VDD,VSS;
  output OUT;

  assign #(21.7 * 1.0) OUT = S & ~A | ~S & ~B;

endmodule

`timescale 1ps/1fs
module DG_MXN2_3X1 (S,A,B,OUT,VDD,VSS);
  input S,A,B,VDD,VSS;
  output OUT;

  assign #(15.4 * 1.0) OUT = S & ~A | ~S & ~B;

endmodule

`timescale 1ps/1fs
module DG_SNGL2DIFF_1X2 (IN,OUTP,OUTN,VDD,VSS);
  input IN,VDD,VSS;
  output OUTP,OUTN;
  wire OUTP,OUTN;

  // assign #(0 * 1.0) P =  IN;
  assign #(20 * 1.0) OUTP =  IN;
  assign #(20 * 1.0) OUTN = ~IN;
  // buf BF1 (OUTP,IN);
  // not INV1 (OUTN,IN);

endmodule

`timescale 1ps/1fs
module DG_S2DIFF_1X2 (IN,OUTP,OUTN,VDD,VSS);
  input IN,VDD,VSS;
  output OUTP,OUTN;
  wire OUTP,OUTN;

  // assign #(0 * 1.0) P =  IN;
  assign #(20 * 1.0) OUTP =  IN; // not CHECKED BY SIMULATION
  assign #(20 * 1.0) OUTN = ~IN;
  // buf BF1 (OUTP,IN);
  // not INV1 (OUTN,IN);

endmodule // OF DG_S2DIFF

`timescale 1ps/1fs
module DG_DIFF_BFR (DP,DN,OP,ON,VDD,VSS);
  input DP,DN,VDD,VSS;
  output OP,ON;

  assign #(20 * 1.0) OP = DP;
  assign #(20 * 1.0) ON = DN;

endmodule

`timescale 1ps/1fs
module DG_DFLP_R_3X1 (D,R,CP,CN,QP,QN,VDD,VSS);
  input D,R,CP,CN,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    if (R)
      begin
        QP <= #(20 * 1.0) 0;
        QN <= #(20 * 1.0) 1;
      end
    else
      begin
        QP <= #(75 * 1.0) D; // NON-BLOCKING assignMENT OCCUR SIMULTANEOUSLY
        QN <= #(75 * 1.0) ~D;
      end

endmodule

`timescale 1ps/1fs
module DG_LTCHR_DIFF (DP,DN,R,CP,CN,QP,QN,VDD,VSS);
  input DP,DN,R,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP, QN;

  specify
    (CP,CN,DP,DN *> QP) = (40 * 1.0);
    (CP,CN,DP,DN *> QN) = (40 * 1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 0;
    end

  always @(DP or CP or DN or CN or R)
    begin
      if (R)
        begin
          QP <= 0;
          QN <= ~0;
        end
      else
        begin
          if (CP & ~CN)
            begin
              QP <= DP;
              QN <= ~DP;
            end
        end
    end

endmodule

`timescale 1ps/1fs

module DG_L_DIFF (DP,DN,CP,CN,QP,QN,VDD,VSS);
  input DP,DN,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP, QN;

  specify
    (CP,CN,DP,DN *> QP) = (40 * 1.0);  // not CHECKED BY SIMULATION
    (CP,CN,DP,DN *> QN) = (40 * 1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 0;
    end

  always @(DP or CP or DN or CN)
    begin
      if (CP & ~CN)
        begin
          QP <= DP;
          QN <= ~DP;
        end
    end

endmodule // DG_L_DIFF

`timescale 1ps/1fs

module DG_LR_DIFF (DP,DN,R,CP,CN,QP,QN,VDD,VSS);
  input DP,DN,R,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP, QN;

  specify
    (CP,CN,DP,DN *> QP) = (40 * 1.0);
    (CP,CN,DP,DN *> QN) = (40 * 1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 0;
    end

  always @(DP or CP or DN or CN or R)
    begin
      if (R)
        begin
          QP <= 0;
          QN <= ~0;
        end
      else if (CP & ~CN)
        begin
          QP <= DP;
          QN <= ~DP;
        end
    end

endmodule // DG_LR_DIFF

`timescale 1ps/1fs

module DG_LR6X2_DIFF (DP,DN,RP,RN,CP,CN,QP,QN,VDD,VSS);
  input DP,DN,RP,RN,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP, QN;

  specify
    (CP,CN,DP,DN *> QP) = (15 * 1.0);  // Not by sim
    (CP,CN,DP,DN *> QN) = (15 * 1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 0;
    end

  always @(DP or CP or DN or CN or RP)
    begin
      if (RP)
        begin
          QP <= 0;
          QN <= ~0;
        end
      else if (CP & ~CN)
        begin
          QP <= DP;
          QN <= ~DP;
        end
    end

endmodule // DG_LR6X2_DIFF

`timescale 1ps/1fs

module FADDR_3X2 (CIN,A,B,SUM,COUT,VDD,VSS);
  input CIN,A,B;
  output SUM,COUT;
  input VDD,VSS;

  specify
    (CIN *> SUM) = (26.5*1.0, 19.5*1.0);
    (CIN *> COUT) = (14.0*1.0, 12.9*1.0);
    (A *> SUM) = (36.1*1.0, 20.7*1.0);
    (A *> COUT) = (14.0*1.0, 21.0*1.0);
    (B *> SUM) = (36.6*1.0, 20.9*1.0);
    (B *> COUT) = (14.3*1.0, 21.3*1.0);
  endspecify

  assign SUM = CIN ^ A ^ B;
  assign COUT = (A & B) | (A & CIN) | (B & CIN);
endmodule

`timescale 1ps/1fs

module HADDR_2X2 (CIN,A,SUM,COUT,VDD,VSS);
  input CIN,A;
  output SUM,COUT;
  input VDD,VSS;

  specify
    (CIN *> SUM) = (25.9*1.0, 21.8*1.0);
    (CIN *> COUT) = (17.7*1.0, 12.6*1.0);
    (A *> SUM) = (25.6*1.0, 22.3*1.0);
    (A *> COUT) = (18.1*1.0, 13.1*1.0);
  endspecify

  assign SUM = CIN ^ A;
  assign COUT = CIN & A;
endmodule

`timescale 1ps/1fs

module HADDRA (CIN,A,SUM,COUT,VDD,VSS);
  input CIN,A;
  output SUM,COUT;
  input VDD,VSS;

  specify
    (CIN *> SUM) = (25.9*1.0, 21.8*1.0);
    (CIN *> COUT) = (17.7*1.0, 12.6*1.0);
    (A *> SUM) = (25.6*1.0, 22.3*1.0);
    (A *> COUT) = (18.1*1.0, 13.1*1.0);
  endspecify

  assign SUM = CIN ^ A;
  assign COUT = CIN & A;
endmodule

`timescale 1ps/1fs

module HADDRB (CIN,A,SUM,COUT,VDD,VSS);
  input   CIN,A;
  output  SUM,COUT;
  input   VDD,VSS;

  specify
    (CIN *> SUM) = (22.6*1.0, 20.1*1.0);
    (CIN *> COUT) = (12.5*1.0, 14.5*1.0);
    (A *> SUM) = (23.7*1.0, 20.5*1.0);
    (A *> COUT) = (13.4*1.0, 15.6*1.0);
  endspecify

  assign SUM = ~(CIN ^ A);
  assign COUT = CIN | A;
endmodule

`timescale 1ps/1fs

module HADDRC (CIN,A,ZERO,SUM,COUT,VDD,VSS);
  input   CIN,A,ZERO;
  output  SUM,COUT;
  input   VDD,VSS;

  specify
    (CIN *> SUM) = (24.4*1.0, 17.7*1.0);
    (CIN *> COUT) = (15.3*1.0, 12.5*1.0);
    (A *> SUM) = (25.6*1.0, 19.4*1.0);
    (A *> COUT) = (17.5*1.0, 13.5*1.0);
    (ZERO *> SUM) = (12.8*1.0, 3.9*1.0);
  endspecify

  assign SUM = ~(CIN ^ A) & ~ZERO;
  assign COUT = CIN | A;
endmodule // KM_HADDRC

`timescale 1ps/1fs

module DG_LTCH_3X1 (D,CP,CN,QP,VDD,VSS);
  input D,CP,CN;
  output QP;
  input VDD,VSS;

  reg QP;

  specify
    (CP,CN,D *> QP) = (16.9*1.0);
  endspecify

  initial
    begin
      QP = 0;
    end

  always @(D or CP or CN)
    begin
      if (CP & ~CN)
        begin
          QP <= D;
        end
    end

endmodule

`timescale 1ps/1fs

module DG_LTCHR_3X1 (D,R,CLK,QP,VDD,VSS);
  input D,R,CLK;
  output QP;
  input VDD,VSS;

  reg STR;

  initial
    begin
      STR = 0;
    end

  always @(R)
    begin
      if (R)
        begin
          STR <= #(21.1*1.0) 0;
        end
      else
        begin
          if (CLK)
            STR <= #(21.1*1.0) D;
        end
    end

  always @(D or CLK)
    begin
      if (R)
        begin
          STR <= #(21.1*1.0) 0;
        end
      else
        begin
          if (CLK)
            STR <= #(21.1*1.0) D;
        end
    end

  assign QP = STR;

endmodule

`timescale 1ps/1fs

module DG_LTCHS_3X1 (D,S,CLK,QP,VDD,VSS);
  input D,S,CLK;
  output QP;
  input VDD,VSS;

  reg STR;

  initial
    begin
      STR = 1;
    end

  always @(S)
    begin
      if (S)
        begin
          STR <= #(17.9*1.0) 1;
        end
      else
        begin
          if (CLK)
            STR <= #(17.9*1.0) D;
        end
    end

  always @(D or CLK)
    begin
      if (S)
        begin
          STR <= #(21.1*1.0) 1;
        end
      else
        begin
          if (CLK)
            STR <= #(17.9*1.0) D;
        end
    end

  assign QP = STR;

endmodule

`timescale 1ps/1fs

module DG_LTCHR_4X1 (D,R,CP,CN,QP,VDD,VSS);
  input D,R,CP,CN;
  output QP;
  input VDD,VSS;

  reg STR;

  initial
    begin
      STR = 0;
    end

  always @(R)
    begin
      if (R)
        begin
          STR <= #(21.1*1.0) 0;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(21.1*1.0) D;
        end
    end

  always @(D or CP or CN)
    begin
      if (R)
        begin
          STR <= #(21.1*1.0) 0;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(21.1*1.0) D;
        end
    end

  assign QP = STR;

endmodule

`timescale 1ps/1fs
module DG_LTCHS_4X1 (D,S,CP,CN,QP,VDD,VSS);
  input D,S,CP,CN;
  output QP;
  input VDD,VSS;

  reg STR;

  initial
    begin
      STR = 1;
    end

  always @(S)
    begin
      if (S)
        begin
          STR <= #(17.9*1.0) 1;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(17.9*1.0) D;
        end
    end

  always @(D or CP or CN)
    begin
      if (S)
        begin
          STR <= #(21.1*1.0) 1;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(17.9*1.0) D;
        end
    end

  assign QP = STR;

endmodule

`timescale 1ps/1fs
module DG_LTCHSN_4X1 (D,SN,CP,CN,QP,VDD,VSS);
  input D,SN,CP,CN;
  output QP;
  input VDD,VSS;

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
        begin

          STR <= #(22.9*1.0) 1;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(22.9*1.0) D;
        end
    end

  always @(D or CP or CN)
    begin
      if (~S_N)
        begin
          STR <= #(22.9*1.0) 1;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(22.9*1.0) D;
        end
    end

  assign QP = STR;

endmodule

`timescale 1ps/1fs

module DG_LTCHSN_6X1 (D,SN,INIT,INITN,CP,CN,QP,VDD,VSS);
  input D,SN,INIT,INITN,CP,CN;
  output QP;
  input VDD,VSS;

  reg STR;
  initial
    begin
      STR = 0;
    end

  always @(INIT)
    begin
      STR <= #(21.9*1.0) ~SN;
    end

  always @(D or CP or CN)
    begin
      if (INIT)
        begin
          STR <= #(21.9*1.0) ~SN;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(21.9*1.0) D;
        end
    end

  assign QP = STR;

endmodule

`timescale 1ps/1fs

module DG_LTCHSN_5X1 (D,SN,INIT,CP,CN,QP,VDD,VSS);
  input D,SN,INIT,CP,CN;
  output QP;
  input VDD,VSS;
  reg STR;

  initial
    begin
      STR = 0;
    end

  always @(INIT)
    begin
      STR <= #(18.6*1.0) ~SN;
    end

  // always @(D or CP or CN or posedge INIT)
  always @(D or CP or CN or INIT)
    begin
      if (INIT)
        begin
          STR <= #(18.6*1.0) ~SN;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(18.6*1.0) D;
        end
    end

  assign QP = STR;

endmodule

`timescale 1ps/1fs

module DG_DVD2_2X1 (CP,CN,QP,VDD,VSS);
  input CP,CN,VDD,VSS;
  output QP;
  reg QP;

  specify
    (negedge CP *> (QP : CP)) = (22.0*1.0);
  endspecify

  initial
    begin
      QP = 0;
    end

  always @(negedge CP or posedge CN)
    begin
      QP <= ~QP;
    end

endmodule

`timescale 1ps/1fs

module DG_DVD2_DIFF (CP,CN,QP,QN,VDD,VSS);
  input CP,CN,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (negedge CP *> (QP : CP)) = (22.0*1.0);
    (posedge CN *> (QN : CN)) = (22.0*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge CN)
    begin
      QP <= ~QP;
      QN <= QP;
    end

endmodule

`timescale 1ps/1fs

module DG_DFFR_3X2 (D, R, CP, QP, QN, VDD, VSS);
  input D,R,CP;
  output QP,QN;
  input VDD,VSS;

  reg QP,QN;

  specify
    (negedge CP *> (QP +: D)) = (32.1*1.0);
    (R *> QP) = (32.1*1.0);
    (R *> QN) = (32.1*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (R)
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

endmodule // DG_DFFR_3X2

`timescale 1ps/1fs

module DG_DFFR_4X2 (D, R, CP, CN, QP, QN, VDD, VSS);
  input D,R,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP,QN;

  specify
    (negedge CP *> (QP +: D)) = (32.1*1.0);
    (posedge CN *> (QN -: D)) = (32.1*1.0);
    (R *> QP) = (32.1*1.0);
    (R *> QN) = (32.1*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (R)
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

`timescale 1ps/1fs

module DG_D_3X2 (D, CP, CN, QP, QN, VDD, VSS);
  input D,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP,QN;

  specify
    (negedge CP *> (QP +: D)) = (31.5*1.0);
    (posedge CN *> (QN -: D)) = (31.5*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        begin
          QP <= D;
          QN <= ~D;
        end
    end

endmodule // DG_D_3X2

`timescale 1ps/1fs

module DG_RG_2X1 (D, CLK, QP, VDD, VSS);
  input D,CLK;
  output QP;
  input VDD,VSS;

  reg STATE;

  specify
    (negedge CLK *> (QP +: D)) = (28.3*1.0);
  endspecify

  initial
    begin
      STATE = 0;
    end

  always @(negedge CLK)
    begin
      if ($time < 100.0)
        begin
          STATE <= 0;
        end
      else
        begin
          STATE <= D;
        end
    end

  assign QP = STATE;

endmodule // DG_RG_2X1

`timescale 1ps/1fs

module DG_RG_3X1 (D, R, CLK, QP, VDD, VSS);
  input D,R, CLK;
  output QP;
  input VDD,VSS;

  reg STATE;

  specify
    (negedge CLK *> (QP +: D)) = (28.3*1.0);
    (R *> QP) = (28.3*1.0);
  endspecify

  initial
    begin
      STATE = 0;
    end

  always @(negedge CLK or posedge R)
    begin
      if ($time < 100.0)
        begin
          STATE <= 0;
        end
      else
        if (R)
          begin
            STATE <= 0;
          end
        else
          begin
            STATE <= D;
          end
    end

  assign QP = STATE;

endmodule // DG_RG_3X1

`timescale 1ps/1fs

module DG_DR_3X2 (D, R, CLK, QP, QN, VDD, VSS);
  input D,R,CLK;
  output QP,QN;
  input VDD,VSS;

  reg STATE;

  specify
    (negedge CLK *> (QP +: D)) = (31.5*1.0);
    (R *> QP) = (31.5*1.0);
    (R *> QN) = (31.5*1.0);
  endspecify

  initial
    begin
      STATE = 0;
    end

  always @(negedge CLK or posedge R)
    begin
      if ($time < 100.0)
        begin
          STATE <= 0;
        end
      else
        if (R)
          begin
            STATE <= 0;
          end
        else
          begin
            STATE <= D;
          end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_DR_3X2

`timescale 1ps/1fs

module DG_DS_3X2 (D, S, CLK, QP, QN, VDD, VSS);
  input D,S,CLK;
  output QP,QN;
  input VDD,VSS;

  reg STATE;

  specify
    (negedge CLK *> (QP +: D)) = (32.6*1.0);
    (S *> QP) = (32.6*1.0);
    (S *> QN) = (32.6*1.0);
  endspecify

  initial
    begin
      STATE = 1;
    end

  always @(negedge CLK or posedge S)
    begin
      if ($time < 100.0)
        begin
          STATE = 1;
        end
      else
        if (S)
          begin
            STATE <= 1;
          end
        else
          begin
            STATE <= D;
          end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule

`timescale 1ps/1fs

module DG_DR_4X1 (D, R, CP, CN, QP, VDD, VSS);
  input D,R,CP,CN;
  output QP;
  input VDD,VSS;

  reg QP;

  specify
    (negedge CP *> (QP +: D)) = (31.5*1.0);
    (R *> QP) = (31.5*1.0);
  endspecify

  initial
    begin
      QP = 0;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
        end
      else
        if (R)
          begin
            QP <= 0;
          end
        else
          begin
            QP <= D;
          end
    end

endmodule // DG_DR_4X1

`timescale 1ps/1fs

module DG_DR_4X2 (D, R, CP, CN, QP, QN, VDD, VSS);
  input D,R,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP,QN;

  specify
    (negedge CP *> (QP +: D)) = (31.5*1.0);
    (posedge CN *> (QN -: D)) = (31.5*1.0);
    (R *> QP) = (31.5*1.0);
    (R *> QN) = (31.5*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (R)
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

`timescale 1ps/1fs

module DG_DS_4X2 (D, S, CP, CN, QP, QN, VDD, VSS);
  input D,S,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP,QN;

  specify
    (negedge CP *> (QP +: D)) = (32.6*1.0);
    (posedge CN *> (QN -: D)) = (32.6*1.0);
    (S *> QP) = (32.6*1.0);
    (S *> QN) = (32.6*1.0);
  endspecify

  initial
    begin
      QP = 1;
      QN = 0;
    end

  always @(negedge CP or posedge S)
    begin
      if ($time < 100.0)
        begin
          QP = 1;
          QN = 0;
        end
      else
        if (S)
          begin
            QP <= 1;
            QN <= 0;
          end
        else
          begin
            QP <= D;
            QN <= ~D;
          end
    end

endmodule

`timescale 1ps/1fs

module DG_DLR_5X2 (L,D1,D2,R,CP,QP,QN,VDD,VSS);
  input L,D1,D2,R,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, L, D1, D2, R *> QP, QN) = (45.5*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (R)
          begin
            QP <= 0;
            QN <= 1;
          end
        else
          begin
            QP <= L ? D2 : D1;
            QN <= L ? ~D2 : ~D1;
          end
    end

endmodule // DG_DLR_5X2

`timescale 1ps/1fs

module DG_JKR_4X2 (J,K,R,CP,QP,QN,VDD,VSS);
  input J,K,R,CP,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CP, J, K, R *> QP, QN) = (32.7*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (R)
          begin
            QP <= 0;
            QN <= 1;
          end
        else
          begin
            QP <= QP?~K:J;
            QN <= QP?K:~J;
          end
    end

endmodule // DG_JKR_4X2

`timescale 1ps/1fs

module DG_JKR_5X2 (J,K,R,CP,CN,QP,QN,VDD,VSS);
  input J,K,R,CP,CN,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CP, CN, J, K, R *> QP, QN) = (32.7*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (R)
          begin
            QP <= 0;
            QN <= 1;
          end
        else
          begin
            QP <= QP?~K:J;
            QN <= QP?K:~J;
          end
    end

endmodule

`timescale 1ps/1fs

module DG_JKS_4X2 (J,K,S,CP,QP,QN,VDD,VSS);
  input J,K,S,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, J, K, S *> QP, QN) = (32.7*1.0);
  endspecify

  initial
    begin
      QP = 1;
      QN = 0;
    end

  always @(negedge CP or posedge S)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (S)
          begin
            QP <= 1;
            QN <= 0;
          end
        else
          begin
            QP <= QP?~K:J;
            QN <= QP?K:~J;
          end
    end

endmodule

`timescale 1ps/1fs

module DG_JKS_5X2 (J,K,S,CP,CN,QP,QN,VDD,VSS);
  input J,K,S,CP,CN,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, CN, J, K, S *> QP, QN) = (32.7*1.0);
  endspecify

  initial
    begin
      QP = 1;
      QN = 0;
    end

  always @(negedge CP or posedge S)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (S)
          begin
            QP <= 1;
            QN <= 0;
          end
        else
          begin
            QP <= QP?~K:J;
            QN <= QP?K:~J;
          end
    end

endmodule

`timescale 1ps/1fs

module DG_TR_FF (T,R,CP,QP,QN,VDD,VSS);
  input T,R,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, T, R *> QP, QN) = (46.4*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (R)
          begin
            QP <= 0;
            QN <= 1;
          end
        else
          begin
            QP <= (T?QN:QP);
            QN <= (T?QP:QN);
          end
    end

endmodule // DG_TR_FF

`timescale 1ps/1fs

module DG_TDR_5X2 (L,D,T,R,CP,QP,QN,VDD,VSS);
  input L,D,T,R,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, L, D, T, R *> QP, QN) = (46.3*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (R)
          begin
            QP <= 0;
            QN <= 1;
          end
        else
          begin
            QP <= L ? D : (T?QN:QP);
            QN <= L ? ~D : (T?QP:QN);
          end
    end

endmodule // DG_TDR_5X2

`timescale 1ps/1fs

module DG_TDR_6X2 (L,D,T,R,CP,CN,QP,QN,VDD,VSS);
  input L,D,T,R,CP,CN,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, CN, L, D, T, R *> QP, QN) = (46.3*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (R)
          begin
            QP <= 0;
            QN <= 1;
          end
        else
          begin
            QP <= L ? D : (T?QN:QP);
            QN <= L ? ~D : (T?QP:QN);
          end
    end

endmodule // DG_TDR_6X2

`timescale 1ps/1fs

module DG_TL_FF (L,D,TN,R,CP,QP,QN,VDD,VSS);
  input L,D,TN,R,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, L, D, TN, R *> QP, QN) = (46.3*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (R)
          begin
            QP <= 0;
            QN <= 1;
          end
        else
          begin
            QP <= L ? D : (~TN?QN:QP);
            QN <= L ? ~D : (~TN?QP:QN);
          end
    end

endmodule // DG_TL_FF

`timescale 1ps/1fs

module DG_TLDR_5X2 (L,D,T,R,CP,QP,QN,VDD,VSS);
  input L,D,T,R,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, L, D, T, R *> QP, QN) = (46.3*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (R)
          begin
            QP <= 0;
            QN <= 1;
          end
        else
          begin
            QP <= L ? D : (T?QN:QP);
            QN <= L ? ~D : (T?QP:QN);
          end
    end

endmodule // DG_TLDR_5X2

`timescale 1ps/1fs

module DG_JKDR_6X2 (L,D,J,K,R,CP,QP,QN,VDD,VSS);
  input L,D,J,K,R,CP,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CP, L, D, J, K, R *> QP, QN) = (46.3*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (R)
          begin
            QP <= 0;
            QN <= 1;
          end
        else
          begin
            QP <= L ? D : (QP?~K:J);
            QN <= L ? ~D : (QP?K:~J);
          end
    end

endmodule

`timescale 1ps/1fs

module DG_JKDS_6X2 (L,D,J,K,S,CP,QP,QN,VDD,VSS);
  input L,D,J,K,S,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, L, D, J, K, S *> QP, QN) = (46.2*1.0);
  endspecify

  initial
    begin
      QP = 1;
      QN = 0;
    end

  always @(negedge CP or posedge S)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (S)
          begin
            QP <= 1;
            QN <= 0;
          end
        else
          begin
            QP <= L ? D : (QP?~K:J);
            QN <= L ? ~D : (QP?K:~J);
          end
    end

endmodule

`timescale 1ps/1fs

module DG_JKDUR_7X2 (U,L,D,J,K,R,CP,QP,QN,VDD,VSS);
  input U,L,D,J,K,R,CP,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CP, U, L, D, J, K, R *> QP, QN) = (46.4*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (R)
          begin
            QP <= 0;
            QN <= 1;
          end
        else
          begin
            QP <= U ? (L ? D : (QP?~K:J)) : QP;
            QN <= U ? (L ? ~D : (QP?K:~J)) : QN;
          end
    end

endmodule

`timescale 1ps/1fs

module DG_JKDUS_7X2 (U,L,D,J,K,S,CP,QP,QN,VDD,VSS);
  input U,L,D,J,K,S,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, U, L, D, J, K, S *> QP, QN) = (46.2*1.0);
  endspecify

  initial
    begin
      QP = 1;
      QN = 0;
    end

  always @(negedge CP or posedge S)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (S)
          begin
            QP <= 1;
            QN <= 0;
          end
        else
          begin
            QP <= U ? (L ? D : (QP?~K:J)) : QP;
            QN <= U ? (L ? ~D : (QP?K:~J)) : QN;
          end
    end

endmodule

`timescale 1ps/1fs

module DG_DLUR_6X2 (U,L,LI,D,R,CP,QP,QN,VDD,VSS);
  input U,L,LI,D,R,CP,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CP, U, L, LI, D, R *> QP, QN) = (46.6*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (R)
          begin
            QP <= 0;
            QN <= 1;
          end
        else
          begin
            QP <= U ? (L ? LI : D) : QP;
            QN <= U ? (L ? ~LI : ~D) : QN;
          end
    end

endmodule

`timescale 1ps/1fs

module DG_DLUS_6X2 (U,L,LI,D,S,CP,QP,QN,VDD,VSS);
  input U,L,LI,D,S,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, U, L, LI, D, S *> QP, QN) = (45.2*1.0);
  endspecify

  initial
    begin
      QP = 1;
      QN = 0;
    end

  always @(negedge CP or posedge S)
    begin
      if ($time < 100.0)
        begin
          QP = 1;
          QN = 0;
        end
      else
        if (S)
          begin
            QP <= 1;
            QN <= 0;
          end
        else
          begin
            QP <= U ? (L ? LI : D) : QP;
            QN <= U ? (L ? ~LI : ~D) : QN;
          end
    end

endmodule // DG_DLUS_6X2

`timescale 1ps/1fs

module DG_DX_4X2 (D,INIT,D0,CLK,QP,QN,VDD,VSS);
  input D,INIT,D0,CLK,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CLK, D, INIT, D0 *> QP, QN) = (28.1*1.0);
  endspecify

  initial
    begin
      QP = D0;
      QN = ~D0;
    end

  always @(negedge CLK  or posedge INIT)
    begin
      if ($time < 100.0)
        begin
          QP <= D0;
          QN <= ~D0;
        end
      else if (INIT)
        begin
          QP <= D0;
          QN <= ~D0;
        end
      else
        begin
          QP <= D;
          QN <= ~D;
        end
    end

endmodule // DX_4X2

`timescale 1ps/1fs

module DG_DUX_5X2 (U,D,INIT,D0,CLK,QP,QN,VDD,VSS);
  input U,D,INIT,D0,CLK,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CLK, U, D, INIT, D0 *> QP, QN) = (46.6*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CLK or posedge INIT)
    begin
      if ($time < 100.0)
        begin
          QP <= D0;
          QN <= ~D0;
        end
      else if (INIT)
        begin
          QP <= D0;
          QN <= ~D0;
        end
      else
        begin
          QP <= U ? D : QP;
          QN <= U ? ~D : QN;
        end
    end

endmodule

`timescale 1ps/1fs

module DG_DLUX_7X2 (U,L,LI,D,INIT,D0,CLK,QP,QN,VDD,VSS);
  input U,L,LI,D,INIT,D0,CLK,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CLK, U, L, LI, D, INIT, D0 *> QP, QN) = (46.6*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CLK or posedge INIT)
    begin
      if ($time < 100.0)
        begin
          QP <= D0;
          QN <= ~D0;
        end
      else if (INIT)
        begin
          QP <= D0;
          QN <= ~D0;
        end
      else
        begin
          QP <= U ? (L ? LI : D) : QP;
          QN <= U ? (L ? ~LI : ~D) : QN;
        end
    end

endmodule

`timescale 1ps/1fs

module DG_TDUR_6X2 (U,L,D,T,R,CLK,QP,QN,VDD,VSS);
  input U,L,D,T,R,CLK,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CLK, U, L, D, T, R *> QP, QN) = (46.4*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CLK or posedge R)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (R)
          begin
            QP <= 0;
            QN <= 1;
          end
        else
          begin
            QP <= U ? (L ? D : (T?QN:QP)) : QP;
            QN <= U ? (L ? ~D : (T?QP:QN)) : QN;
          end
    end

endmodule // DG_TDUR_62

`timescale 1ps/1fs

module DG_DUR_4X2 (U,D,R,CLK,QP,QN,VDD,VSS);
  input U,D,R,CLK,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CLK, U, D, R *> QP, QN) = (46.4*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CLK or posedge R)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        if (R)
          begin
            QP <= 0;
            QN <= 1;
          end
        else
          begin
            QP <= U ? D : QP;
            QN <= U ? ~D : QN;
          end
    end

endmodule // DG_DUR_4X2

`timescale 1ps/1fs

module DG_DR_DIFF (DP, DN, R, CP, CN, QP, QN, VDD, VSS);
  input DP,DN,R,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP;
  wire QN;
  assign QN = ~QP;

  specify
    (CP, CN, DP, DN, R *> QP, QN) = (19.3*1.0);
    (negedge CP *> (QP +: DP)) = (19.3*1.0);
    (posedge CN *> (QN -: DP)) = (19.3*1.0);
    (negedge CP *> (QP +: DN)) = (19.3*1.0);
    (posedge CN *> (QN -: DN)) = (19.3*1.0);
    (R *> QP) = (19.3*1.0);
    (R *> QN) = (19.3*1.0);
  endspecify

  initial
    begin
      QP = 0;
    end

  always @(negedge CP or posedge R)
    begin
      if (R)
        begin
          QP <= 0;
        end
      else if ($time < 100.0)
        begin
          QP = 0;
        end
      else
        QP <= DP;
    end

endmodule // DG_DR_DIFF

`timescale 1ps/1fs

module DG_DRC_DIFF (DP, DN, RP, RN, CP, CN, QP, QN, VDD, VSS);
  input DP,DN,RP, RN,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP;
  wire QN;
  assign QN = ~QP;

  specify
    (CP, CN, DP, DN, RP, RN *> QP, QN) = (19.3*1.0);
    (negedge CP *> (QP +: DP)) = (19.3*1.0);
    (posedge CN *> (QN -: DP)) = (19.3*1.0);
    (negedge CP *> (QP +: DN)) = (19.3*1.0);
    (posedge CN *> (QN -: DN)) = (19.3*1.0);
    (RP *> QP) = (19.3*1.0);
    (RP *> QN) = (19.3*1.0);
  endspecify

  initial
    begin
      QP = 0;
    end

  always @(negedge CP or posedge RP)
    begin
      if (RP)
        begin
          QP <= 0;
        end
      else if ($time < 100.0)
        begin
          QP = 0;
        end
      else
        QP <= DP;
    end

endmodule // DG_DRC_DIFF

`timescale 1ps/1fs

module DG_D_DIFF (DP, DN, CP, CN, QP, QN, VDD, VSS);
  input DP,DN,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP;
  reg QN;


  specify
    (CP, CN, DP, DN *> QP, QN) = (21.0*1.0);
    (negedge CP *> (QP +: DP)) = (21.0*1.0);
    (posedge CN *> (QN -: DP)) = (21.0*1.0);
    (negedge CP *> (QP +: DN)) = (21.0*1.0);
    (posedge CN *> (QN -: DN)) = (21.0*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP)
    begin
      if ($time < 100.0)
        begin
          QP = 0;
          QN = 1;
        end
      else
        begin
          QP <= DP;
          QN <= ~DP;
        end
    end

endmodule // DG_D_DIFF

`timescale 1ps/1fs

module DG_MX_4X1 (S3,S2,S1,S0,D3,D2,D1,D0,OUT,VDD,VSS);
  input S3,S2,S1,S0,D3,D2,D1,D0,VDD,VSS;
  output OUT;

  assign #(18.5 * 1.0)
         OUT = (S0 == 1) ? D0 : 1'BZ,
         OUT = (S1 == 1) ? D1 : 1'BZ,
         OUT = (S2 == 1) ? D2 : 1'BZ,
         OUT = (S3 == 1) ? D3 : 1'BZ;
endmodule

`timescale 1ps/1fs

module DG_EMX_4X1 (ENBL,S3,S2,S1,S0,D3,D2,D1,D0,OUT,VDD,VSS);
  input ENBL,S3,S2,S1,S0,D3,D2,D1,D0,VDD,VSS;
  output OUT;

  assign #(20.0 * 1.0)
         OUT = (ENBL == 1) ? ((S0 == 1) ? D0 : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S1 == 1) ? D1 : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S2 == 1) ? D2 : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S3 == 1) ? D3 : 1'BZ) : 1'B0;
endmodule

`timescale 1ps/1fs

module KM_EMX_4X1 (ENBL,S3,S2,S1,S0,D3,D2,D1,D0,OUT,VDD,VSS);
  input ENBL,S3,S2,S1,S0,D3,D2,D1,D0,VDD,VSS;
  output OUT;

  assign #(20.0 * 1.0)
         OUT = (ENBL == 1) ? ((S0 == 1) ? D0 : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S1 == 1) ? D1 : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S2 == 1) ? D2 : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S3 == 1) ? D3 : 1'BZ) : 1'B0;
endmodule

`timescale 1ps/1fs

module DG_TDUX_7X2 (U,L,D,T,Q0,INIT,CLK,QP,QN,VDD,VSS);
  input U,L,D,T,Q0,INIT,CLK,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (U,L,D,T,Q0,INIT,CLK *> QP, QN) = (43.0*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CLK or posedge INIT)
    begin
      if ($time < 100.0)
        begin
          QP = Q0;
          QN = ~Q0;
        end
      else if (INIT)
        begin
          QP <= Q0;
          QN <= ~Q0;
        end
      else
        begin
          QP <= U ? (L ? D : (T ? QN : QP)) : QP;
          QN <= U ? (L ? ~D : (T ? QP : QN)) : QN;
        end
    end

endmodule // DG_TDUX_7X2

`timescale 1ps/1fs

module DG_JKDUX_8X2 (U,L,D,J,K,Q0,INIT,CLK,QP,QN,VDD,VSS);
  input U,L,D,J,K,Q0,INIT,CLK,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (U,L,D,J,K,Q0,INIT,CLK *> QP, QN) = (43.1*1.0);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CLK or posedge INIT)
    begin
      if ($time < 100.0)
        begin
          QP = Q0;
          QN = ~Q0;
        end
      else if (INIT)
        begin
          QP <= Q0;
          QN <= ~Q0;
        end
      else
        begin
          QP <= U ? (L ? D : (QP?~K:J)) : QP;
          QN <= U ? (L ? ~D : (QP?K:~J)) : QN;
        end
    end

endmodule // DG_JKDUX_8X2

`timescale 1ps/1fs

module DG_NAB_C2 (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(18.7 * 1.0) OUT = ~(A & B | C);

endmodule

`timescale 1ps/1fs

module DG_NAB_AC (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(12.1 * 1.0) OUT = ~(A & (B | C));

endmodule

`timescale 1ps/1fs

module DG_NABC_ABD (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(8.8 * 1.0) OUT = ~(A & B & (C | D));

endmodule

`timescale 1ps/1fs

module DG_NA_BC_BD (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(17.0 * 1.0) OUT = ~(A | (B & (C | D)));

endmodule

`timescale 1ps/1fs

module DG_NAC_AD_BC_BD (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(14.4 * 1.0) OUT = ~((A | B) & (C | D));

endmodule

`timescale 1ps/1fs

module DG_NA_BCD (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(13.4 * 1.0) OUT = ~(A | (B & C & D));

endmodule

`timescale 1ps/1fs

module DG_NAB_CDA_CDB (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(12.6 * 1.0) OUT = ~((A & B) | ((A | B) & C & D));

endmodule

`timescale 1ps/1fs

module DG_NAB_AC_BC (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(20.2 * 1.0) OUT = ~(A & (B | C) | (B & C));

endmodule

`timescale 1ps/1fs

module DG_NA_BC (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(13.5 * 1.0) OUT = ~(A | (B & C));

endmodule

`timescale 1ps/1fs

module DG_PRGT4 (A3,A2,A1,A0,B3,B2,B1,B0,P,VDD,VSS);
  input A3,A2,A1,A0,B3,B2,B1,B0,VDD,VSS;
  output P;

  assign #(13.0 * 1.0) P = (A0 | B0) & (A1 | B1) & (A2 | B2) & (A3 | B3);

endmodule

`timescale 1ps/1fs

module DG_PRPA (A3,A2,A1,A0,B0,P,VDD,VSS);
  input A3,A2,A1,A0,B0,VDD,VSS;
  output P;

  assign #(12.3 * 1.0) P = (A0 | B0) & A1 & A2 & A3;

endmodule

`timescale 1ps/1fs

module DG_PRPB (A3,A2,A1,A0,P,VDD,VSS);
  input A3,A2,A1,A0,VDD,VSS;
  output P;

  assign #(9.0 * 1.0) P = A0 & A1 & A2 & A3;

endmodule

module DG_PRPF (A3,A2,A1,A0,B7,P,VDD,VSS);
  input A3,A2,A1,A0,B7,VDD,VSS;
  output P;

  assign #(12.3 * 1.0) P = (A3 | B7) & A0 & A1 & A2;

endmodule

`timescale 1ps/1fs

module DG_TILO (OUT,VDD,VSS);
  input VDD,VSS;
  output OUT;

  assign OUT = 0;

endmodule

`timescale 1ps/1fs

module DG_TIHI (OUT,VDD,VSS);
  input VDD,VSS;
  output OUT;

  assign OUT = 1;

endmodule

`timescale 1ps/1fs

module DG_DMMY (VDD,VSS);
  input VDD,VSS;
endmodule

