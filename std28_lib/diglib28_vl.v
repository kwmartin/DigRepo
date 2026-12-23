
`define DLY_MLTPLY 1.0 // CHANGE FOR DIFFERENT TECHNOLOGIES
`define INIT_TIME 200 // THE TIME TO HOLD THE initialVALUES OF FLIP FLOPS TO HELP RESOLVE VALUES

// `include "TECH_DIG.inc"
`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_INV #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV1 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV1 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule


`timescale 1ps/1fs
module DG_INV1_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV1 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV2 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV2_R * `DLY_MLTPLY, `INV2_F * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV2_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV2_R * `DLY_MLTPLY, `INV2_F * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV4 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV4 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV4_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV4 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV6 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV6 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV6_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV6 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV8 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV8 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV8_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV8 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV16 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV16 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

// DG_INV16_1X1: the same as DG_INV16, named with inputs X outputs as the simple
// gates are to be (designer, 2026-10-23); DG_INV16 is kept for the schematics
// that name it.
module DG_INV16_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV16 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV20 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV20 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV20_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV20 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_BUF1_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  buf #(`BUF1 * `DLY_MLTPLY) bfr1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_BUF2_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  buf #(`BUF2 * `DLY_MLTPLY) bfr1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_BUF4_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  buf #(`BUF4 * `DLY_MLTPLY) bfr1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_BUF6_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  buf #(`BUF6 * `DLY_MLTPLY) bfr1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_BUF8_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  buf #(`BUF8 * `DLY_MLTPLY) bfr1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_BUF16_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  buf #(`BUF16 * `DLY_MLTPLY) bfr1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_BUF20_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  buf #(`BUF20 * `DLY_MLTPLY) bfr1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_NAND1_2X1 #( parameter circuit = "async") (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`NAND1_2 * `DLY_MLTPLY) OUT = ~(A & B);

endmodule

`timescale 1ps/1fs
module DG_NAND2_2X1 #( parameter circuit = "async") (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`NAND2_2 * `DLY_MLTPLY) OUT = ~(A & B);

endmodule

`timescale 1ps/1fs
module DG_NAND1_3X1 #( parameter circuit = "async") (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`NAND1_3 * `DLY_MLTPLY) OUT = ~(A & B &C);

endmodule

`timescale 1ps/1fs
module DG_NAND2_3X1 #( parameter circuit = "async") (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`NAND2_3 * `DLY_MLTPLY) OUT = ~(A & B &C);

endmodule

`timescale 1ps/1fs
module DG_NAND1_4X1 #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NAND1_4 * `DLY_MLTPLY) OUT = ~(A & B & C & D);

endmodule

`timescale 1ps/1fs
module DG_NAND2_4X1 #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);

  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NAND1_4 * `DLY_MLTPLY) OUT = ~(A & B & C & D);

endmodule

`timescale 1ps/1fs
module DG_AND2_2X1 #( parameter circuit = "async") (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`AND2_2 * `DLY_MLTPLY) OUT = (A & B);

endmodule

`timescale 1ps/1fs
module DG_AND4_2X1 #( parameter circuit = "async") (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`AND4_2 * `DLY_MLTPLY) OUT = (A & B);

endmodule

`timescale 1ps/1fs
module DG_AND2_3X1 #( parameter circuit = "async") (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`AND2_3 * `DLY_MLTPLY) OUT = (A & B & C);

endmodule

`timescale 1ps/1fs
module DG_AND4_3X1 #( parameter circuit = "async") (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`AND4_3 * `DLY_MLTPLY) OUT = (A & B & C);

endmodule

`timescale 1ps/1fs
module DG_AND2_4X1 #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`AND2_4 * `DLY_MLTPLY) OUT = A & B & C & D;

endmodule

`timescale 1ps/1fs
module DG_AND4_4X1 #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`AND4_4 * `DLY_MLTPLY) OUT = A & B & C & D;

endmodule

`timescale 1ps/1fs
module DG_NOR1_2X1 #( parameter circuit = "async") (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`NOR1_2 * `DLY_MLTPLY) OUT = ~(A | B);

endmodule

`timescale 1ps/1fs
module DG_NOR2_2X1 #( parameter circuit = "async") (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`NOR2_2 * `DLY_MLTPLY) OUT = ~(A | B);

endmodule

`timescale 1ps/1fs
module DG_NOR1_3X1 #( parameter circuit = "async") (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`NOR1_3 * `DLY_MLTPLY) OUT = ~(A | B | C);

endmodule

`timescale 1ps/1fs
module DG_NOR2_3X1 #( parameter circuit = "async") (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`NOR2_3 * `DLY_MLTPLY) OUT = ~(A | B | C);

endmodule

`timescale 1ps/1fs
module DG_NOR1_4X1 #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NOR1_4 * `DLY_MLTPLY) OUT = ~(A | B | C | D);

endmodule

`timescale 1ps/1fs
module DG_NOR4_4X1 #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NOR4_4 * `DLY_MLTPLY) OUT = ~(A | B | C | D);

endmodule

`timescale 1ps/1fs
module DG_OR2_2X1 #( parameter circuit = "async") (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`OR2_2 * `DLY_MLTPLY) OUT = (A | B);

endmodule

`timescale 1ps/1fs
module DG_OR4_2X1 #( parameter circuit = "async") (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`OR4_2 * `DLY_MLTPLY) OUT = (A | B);

endmodule

`timescale 1ps/1fs
module DG_OR2_3X1 #( parameter circuit = "async") (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`OR2_3 * `DLY_MLTPLY) OUT = (A | B | C);

endmodule

`timescale 1ps/1fs
module DG_OR4_3X1 #( parameter circuit = "async") (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`OR4_3 * `DLY_MLTPLY) OUT = (A | B | C);

endmodule

`timescale 1ps/1fs
module DG_OR2_4X1 #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`OR2_4 * `DLY_MLTPLY) OUT = (A | B | C | D);

endmodule
`timescale 1ps/1fs
module DG_OR4_4X1 #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`OR4_4 * `DLY_MLTPLY) OUT = (A | B | C | D);

endmodule

`timescale 1ps/1fs
module DG_EXOR1_2X1 #( parameter circuit = "async") (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`EXOR1_R * `DLY_MLTPLY, `EXOR1_F * `DLY_MLTPLY) OUT = A & ~B | ~A & B;

endmodule

`timescale 1ps/1fs
module DG_EXOR1_3X1 #( parameter circuit = "async") (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`EXOR3 * `DLY_MLTPLY) OUT = ~A&~B&C | A&~B&~C | ~A&B&~C | A&B&C;

endmodule

`timescale 1ps/1fs
module DG_EXNOR1_2X1 #( parameter circuit = "async") (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`EXNOR1 * `DLY_MLTPLY) OUT = A & B | ~A & ~B;

endmodule

`timescale 1ps/1fs
module DG_EXNOR1_3X1 #( parameter circuit = "async") (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`EXNOR3 * `DLY_MLTPLY) OUT = ~A&B&C | A&~B&C | A&B&~C | ~A&~B&~C;

endmodule

`timescale 1ps/1fs
module DG_MX1_3X1 #( parameter circuit = "async") (S,A,B,OUT,VDD,VSS);
  input S,A,B,VDD,VSS;
  output OUT;

  assign #(`MX1 * `DLY_MLTPLY) OUT = S & A | ~S & B;

endmodule

`timescale 1ps/1fs
module DG_MX2_3X1 #( parameter circuit = "async") (S,A,B,OUT,VDD,VSS);
  input S,A,B,VDD,VSS;
  output OUT;

  assign #(`MX2_R * `DLY_MLTPLY, `MX2_F * `DLY_MLTPLY) OUT = S & A | ~S & B;

endmodule

`timescale 1ps/1fs
module DG_MX4_3X1 #( parameter circuit = "async") (S,A,B,OUT,VDD,VSS);
  input S,A,B,VDD,VSS;
  output OUT;

  assign #(`MX4 * `DLY_MLTPLY) OUT = S & A | ~S & B;

endmodule

`timescale 1ps/1fs
module DG_MXN1_3X1 #( parameter circuit = "async") (S,A,B,OUT,VDD,VSS);
  input S,A,B,VDD,VSS;
  output OUT;

  assign #(`MXN1 * `DLY_MLTPLY) OUT = S & ~A | ~S & ~B;

endmodule

`timescale 1ps/1fs
module DG_MXN2_3X1 #( parameter circuit = "async") (S,A,B,OUT,VDD,VSS);
  input S,A,B,VDD,VSS;
  output OUT;

  assign #(`MXN2_R * `DLY_MLTPLY, `MXN2_F * `DLY_MLTPLY) OUT = S & ~A | ~S & ~B;

endmodule

`timescale 1ps/1fs
module DG_SNGL2DIFF_1X2 #( parameter circuit = "async") (IN,OUTP,OUTN,VDD,VSS);
  input IN,VDD,VSS;
  output OUTP,OUTN;
  wire OUTP,OUTN;

  // assign #(0 * `DLY_MLTPLY) P =  IN;
  assign #(`S2DIFF_P_R*`DLY_MLTPLY, `S2DIFF_P_F*`DLY_MLTPLY) OUTP =  IN;
  assign #(`S2DIFF_N_R*`DLY_MLTPLY, `S2DIFF_N_F*`DLY_MLTPLY) OUTN = ~IN;
  // buf BF1 (OUTP,IN);
  // not INV1 (OUTN,IN);

endmodule

`timescale 1ps/1fs
module DG_S2DIFF_1X2 #( parameter circuit = "async") (IN,OUTP,OUTN,VDD,VSS);
  input IN,VDD,VSS;
  output OUTP,OUTN;
  wire OUTP,OUTN;

  // assign #(0 * `DLY_MLTPLY) P =  IN;
  assign #(`S2DIFF_P_R*`DLY_MLTPLY, `S2DIFF_P_F*`DLY_MLTPLY) OUTP =  IN;
  assign #(`S2DIFF_N_R*`DLY_MLTPLY, `S2DIFF_N_F*`DLY_MLTPLY) OUTN = ~IN;

endmodule // OF DG_S2DIFF

`timescale 1ps/1fs
module DG_SE2DIFF_1X2 #( parameter circuit = "async") (IN,ENBL,OUTP,OUTN,VDD,VSS);
  input IN,ENBL,VDD,VSS;
  output OUTP,OUTN;
  wire OUTP,OUTN;

  // assign #(0 * `DLY_MLTPLY) P =  IN;
  assign #(20 * `DLY_MLTPLY) OUTP = ENBL == 1 ? IN : 0; // not CHECKED BY SIMULATION
  assign #(20 * `DLY_MLTPLY) OUTN = ENBL == 1 ? ~IN : 1;

endmodule // OF DG_SE2DIFF

`timescale 1ps/1fs
module DG_DIFF_BFR #( parameter circuit = "async") (DP,DN,OP,ON,VDD,VSS);
  input DP,DN,VDD,VSS;
  output OP,ON;

  assign #(20 * `DLY_MLTPLY) OP = DP;
  assign #(20 * `DLY_MLTPLY) ON = DN;

endmodule

`timescale 1ps/1fs
module DG_DIFF_BFRE #( parameter circuit = "async") (ENBL,DP,DN,OP,ON,VDD,VSS);
  input ENBL,DP,DN,VDD,VSS;
  output OP,ON;

  assign #(24 * `DLY_MLTPLY) OP = ENBL == 1 ? DP : 0;
  assign #(24 * `DLY_MLTPLY) ON = ENBL == 1 ? DN : 1;

endmodule

`timescale 1ps/1fs
module DG_DFLP_R_3X1 #( parameter circuit = "sync") (D,R,CP,CN,QP,QN,VDD,VSS);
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
        QP <= #(20 * `DLY_MLTPLY) 0;
        QN <= #(20 * `DLY_MLTPLY) 1;
      end
    else
      begin
        QP <= #(75 * `DLY_MLTPLY) D; // NON-BLOCKING assignMENT OCCUR SIMULTANEOUSLY
        QN <= #(75 * `DLY_MLTPLY) ~D;
      end

endmodule

`timescale 1ps/1fs
module DG_LTCHR_DIFF #( parameter circuit = "sync") (DP,DN,R,CP,CN,QP,QN,VDD,VSS);
  input DP,DN,R,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP, QN;

  specify
    (CP,CN,DP,DN *> QP) = (40 * `DLY_MLTPLY);
    (CP,CN,DP,DN *> QN) = (40 * `DLY_MLTPLY);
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

module DG_L_DIFF #( parameter circuit = "sync") (DP,DN,CP,CN,QP,QN,VDD,VSS);
  input DP,DN,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP, QN;

  specify
    (CP,CN,DP,DN *> QP) = (40 * `DLY_MLTPLY);  // not CHECKED BY SIMULATION
    (CP,CN,DP,DN *> QN) = (40 * `DLY_MLTPLY);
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

module DG_LR_DIFF #( parameter circuit = "sync") (DP,DN,R,CP,CN,QP,QN,VDD,VSS);
  input DP,DN,R,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP, QN;

  specify
    (CP,CN,DP,DN *> QP) = (40 * `DLY_MLTPLY);
    (CP,CN,DP,DN *> QN) = (40 * `DLY_MLTPLY);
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

module DG_LR6X2_DIFF #( parameter circuit = "sync") (DP,DN,RP,RN,CP,CN,QP,QN,VDD,VSS);
  input DP,DN,RP,RN,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP, QN;

  specify
    (CP,CN,DP,DN *> QP) = (15 * `DLY_MLTPLY);  // Not by sim
    (CP,CN,DP,DN *> QN) = (15 * `DLY_MLTPLY);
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

module FADDR_3X2 #( parameter circuit = "async") (CIN,A,B,SUM,COUT,VDD,VSS);
  input CIN,A,B;
  output SUM,COUT;
  input VDD,VSS;

  specify
    (CIN *> SUM) = (`FA11R*`DLY_MLTPLY, `FA11F*`DLY_MLTPLY);
    (CIN *> COUT) = (`FA12R*`DLY_MLTPLY, `FA12F*`DLY_MLTPLY);
    (A *> SUM) = (`FA21R*`DLY_MLTPLY, `FA21F*`DLY_MLTPLY);
    (A *> COUT) = (`FA22R*`DLY_MLTPLY, `FA22F*`DLY_MLTPLY);
    (B *> SUM) = (`FA31R*`DLY_MLTPLY, `FA31F*`DLY_MLTPLY);
    (B *> COUT) = (`FA32R*`DLY_MLTPLY, `FA32F*`DLY_MLTPLY);
  endspecify

  assign SUM = CIN ^ A ^ B;
  assign COUT = (A & B) | (A & CIN) | (B & CIN);
endmodule

`timescale 1ps/1fs

module HADDR_2X2 #( parameter circuit = "async") (CIN,A,SUM,COUT,VDD,VSS);
  input CIN,A;
  output SUM,COUT;
  input VDD,VSS;

  specify
    (CIN *> SUM) = (`HA11R*`DLY_MLTPLY, `HA11F*`DLY_MLTPLY);
    (CIN *> COUT) = (`HA12R*`DLY_MLTPLY, `HA12F*`DLY_MLTPLY);
    (A *> SUM) = (`HA21R*`DLY_MLTPLY, `HA21F*`DLY_MLTPLY);
    (A *> COUT) = (`HA22R*`DLY_MLTPLY, `HA22F*`DLY_MLTPLY);
  endspecify

  assign SUM = CIN ^ A;
  assign COUT = CIN & A;
endmodule

`timescale 1ps/1fs

module HADDRA #( parameter circuit = "async") (CIN,A,SUM,COUT,VDD,VSS);
  input CIN,A;
  output SUM,COUT;
  input VDD,VSS;

  specify
    (CIN *> SUM) = (`HA11R*`DLY_MLTPLY, `HA11F*`DLY_MLTPLY);
    (CIN *> COUT) = (`HA12R*`DLY_MLTPLY, `HA12F*`DLY_MLTPLY);
    (A *> SUM) = (`HA21R*`DLY_MLTPLY, `HA21F*`DLY_MLTPLY);
    (A *> COUT) = (`HA22R*`DLY_MLTPLY, `HA22F*`DLY_MLTPLY);
  endspecify

  assign SUM = CIN ^ A;
  assign COUT = CIN & A;
endmodule

`timescale 1ps/1fs

module HADDRB #( parameter circuit = "async") (CIN,A,SUM,COUT,VDD,VSS);
  input   CIN,A;
  output  SUM,COUT;
  input   VDD,VSS;

  specify
    (CIN *> SUM) = (`HB11R*`DLY_MLTPLY, `HB11F*`DLY_MLTPLY);
    (CIN *> COUT) = (`HB12R*`DLY_MLTPLY, `HB12F*`DLY_MLTPLY);
    (A *> SUM) = (`HB21R*`DLY_MLTPLY, `HB21F*`DLY_MLTPLY);
    (A *> COUT) = (`HB22R*`DLY_MLTPLY, `HB22F*`DLY_MLTPLY);
  endspecify

  assign SUM = ~(CIN ^ A);
  assign COUT = CIN | A;
endmodule

`timescale 1ps/1fs

module HADDRC #( parameter circuit = "async") (CIN,A,ZERO,SUM,COUT,VDD,VSS);
  input   CIN,A,ZERO;
  output  SUM,COUT;
  input   VDD,VSS;

  specify
    (CIN *> SUM) = (`HC11R*`DLY_MLTPLY, `HC11F*`DLY_MLTPLY);
    (CIN *> COUT) = (`HC12R*`DLY_MLTPLY, `HC12F*`DLY_MLTPLY);
    (A *> SUM) = (`HC21R*`DLY_MLTPLY, `HC21F*`DLY_MLTPLY);
    (A *> COUT) = (`HC22R*`DLY_MLTPLY, `HC22F*`DLY_MLTPLY);
    (ZERO *> SUM) = (`HC31R*`DLY_MLTPLY, `HC31F*`DLY_MLTPLY);
  endspecify

  assign SUM = ~(CIN ^ A) & ~ZERO;
  assign COUT = CIN | A;
endmodule // KM_HADDRC

`timescale 1ps/1fs

module DG_LTCH_3X1 #( parameter circuit = "sync") (D,CP,CN,QP,VDD,VSS);
  input D,CP,CN;
  output QP;
  input VDD,VSS;

  reg QP;

  specify
    (CP,CN,D *> QP) = (`L1_C2Q*`DLY_MLTPLY);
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

module DG_LTCHR_3X1 #( parameter circuit = "sync") (D,R,CLK,QP,VDD,VSS);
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
          STR <= #(`L2_C2Q*`DLY_MLTPLY) 0;
        end
      else
        begin
          if (CLK)
            STR <= #(`L2_C2Q*`DLY_MLTPLY) D;
        end
    end

  always @(D or CLK)
    begin
      if (R)
        begin
          STR <= #(`L2_C2Q*`DLY_MLTPLY) 0;
        end
      else
        begin
          if (CLK)
            STR <= #(`L2_C2Q*`DLY_MLTPLY) D;
        end
    end

  assign QP = STR;

endmodule

`timescale 1ps/1fs

module DG_LTCHS_3X1 #( parameter circuit = "sync") (D,S,CLK,QP,VDD,VSS);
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
          STR <= #(`L3_C2Q*`DLY_MLTPLY) 1;
        end
      else
        begin
          if (CLK)
            STR <= #(`L3_C2Q*`DLY_MLTPLY) D;
        end
    end

  always @(D or CLK)
    begin
      if (S)
        begin
          STR <= #(`L2_C2Q*`DLY_MLTPLY) 1;
        end
      else
        begin
          if (CLK)
            STR <= #(`L3_C2Q*`DLY_MLTPLY) D;
        end
    end

  assign QP = STR;

endmodule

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

`timescale 1ps/1fs
module DG_LTCHS_4X1 #( parameter circuit = "sync") (D,S,CP,CN,QP,VDD,VSS);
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
          STR <= #(`L3_C2Q*`DLY_MLTPLY) 1;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(`L3_C2Q*`DLY_MLTPLY) D;
        end
    end

  always @(D or CP or CN)
    begin
      if (S)
        begin
          STR <= #(`L2_C2Q*`DLY_MLTPLY) 1;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(`L3_C2Q*`DLY_MLTPLY) D;
        end
    end

  assign QP = STR;

endmodule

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

`timescale 1ps/1fs

module DG_LTCHSN_5X1 #( parameter circuit = "sync") (D,SN,INIT,CP,CN,QP,VDD,VSS);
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
      STR <= #(`L6_C2Q*`DLY_MLTPLY) ~SN;
    end

  // always @(D or CP or CN or posedge INIT)
  always @(D or CP or CN or INIT)
    begin
      if (INIT)
        begin
          STR <= #(`L6_C2Q*`DLY_MLTPLY) ~SN;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(`L6_C2Q*`DLY_MLTPLY) D;
        end
    end

  assign QP = STR;

endmodule

`timescale 1ps/1fs

module DG_DVD2_2X1 #( parameter circuit = "sync") (CP,CN,QP,VDD,VSS);
  input CP,CN,VDD,VSS;
  output QP;
  reg QP;

  specify
    (negedge CP *> (QP : CP)) = (`DVD2_C2Q*`DLY_MLTPLY);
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

module DG_DVD2_DIFF #( parameter circuit = "sync") (CP,CN,QP,QN,VDD,VSS);
  input CP,CN,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (negedge CP *> (QP : CP)) = (`DVD2_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN : CN)) = (`DVD2_C2Q*`DLY_MLTPLY);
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

module DG_DFFR_3X2 #( parameter circuit = "sync") (D, R, CP, QP, QN, VDD, VSS);
  input D,R,CP;
  output QP,QN;
  input VDD,VSS;

  reg QP,QN;

  specify
    (negedge CP *> (QP +: D)) = (`DFFR_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`DFFR_C2Q*`DLY_MLTPLY);
    (R *> QN) = (`DFFR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME)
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

endmodule // DG_DFFR_3X2

`timescale 1ps/1fs

module DG_DFFR_4X2 #( parameter circuit = "sync") (D, R, CP, CN, QP, QN, VDD, VSS);
  input D,R,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP,QN;

  specify
    (negedge CP *> (QP +: D)) = (`DFFR_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN -: D)) = (`DFFR_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`DFFR_C2Q*`DLY_MLTPLY);
    (R *> QN) = (`DFFR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME)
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

module DG_D_3X2 #( parameter circuit = "sync") (D, CP, CN, QP, QN, VDD, VSS);
  input D,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP,QN;

  specify
    (negedge CP *> (QP +: D)) = (`D_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN -: D)) = (`D_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP)
    begin
      if ($time < `INIT_TIME)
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

module DG_RG_2X1 #( parameter circuit = "sync") (D, CLK, QP, VDD, VSS);
  input D,CLK;
  output QP;
  input VDD,VSS;

  reg STATE;

  specify
    (negedge CLK *> (QP +: D)) = (`RG_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = 0;
    end

  always @(negedge CLK)
    begin
      if ($time < `INIT_TIME)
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

endmodule // DG_RG_3X1

`timescale 1ps/1fs

module DG_REG_3X1 #( parameter circuit = "sync") (D, R, CLK, QP, VDD, VSS);
  input D,R,CLK;
  output QP;
  reg QP;
  input VDD,VSS;

  // Self-clock-gated D flip-flop with reset, single output; ungated twin
  // DG_RG_3X1. ENBL is the EXOR of D and STATE, continuous as in the
  // circuit, so data that arrives while CLK is high is taken at that
  // falling edge, like DG_RG_3X1. CLKB is the gated internal clock,
  // CLK & ENBL: two edges per state change.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;

  specify
    (negedge CLK *> (QP +: D)) = (`RG_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`RG_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = 0;
      ENBL = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(D or STATE)
    ENBL = (D != STATE);

  always @(CLK or ENBL)
    CLKB <= CLK & ENBL;

  always @(negedge CLK or posedge R)
    begin
      if ($time < `INIT_TIME)
        STATE <= 0;
      else if (R)
        STATE <= 0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= D;
        end
    end

  // Procedural QP driver: a continuous assign makes iVerilog alias the
  // reg STATE onto the output net once a downstream dummy-load inverter
  // consumes QP, and the change records then lose STATE (the calibration's
  // internal-node unknown). Single-output cells need this; cells with QN
  // keep `assign QP = STATE` like the DG_DER_3X2 template.
  always @(*) QP = STATE;

endmodule // DG_REG_3X1

`timescale 1ps/1fs

module DG_DR_3X1 #( parameter circuit = "sync") (D, R, CLK, QP, VDD, VSS);
  input D,R,CLK;
  output QP;
  input VDD,VSS;

  reg STATE;

  specify
    (negedge CLK *> (QP +: D)) = (`DR_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`DR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = 0;
    end

  always @(negedge CLK or posedge R)
    begin
      if ($time < `INIT_TIME)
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

endmodule // DG_DR_3X1

`timescale 1ps/1fs

module DG_DR_3X2 #( parameter circuit = "sync") (D, R, CLK, QP, QN, VDD, VSS);
  input D,R,CLK;
  output QP,QN;
  input VDD,VSS;

  reg STATE;
  reg CLKB;
  integer chngs;

  specify
    (negedge CLK *> (QP +: D)) = (`DR_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`DR_C2Q*`DLY_MLTPLY);
    (R *> QN) = (`DR_C2Q*`DLY_MLTPLY);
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

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_DR_3X2

`timescale 1ps/1fs

module DG_DER_3X2 #( parameter circuit = "sync") (D, R, CLK, QP, QN, VDD, VSS);
  input D,R,CLK;
  output QP,QN;
  input VDD,VSS;

  // Self-clock-gated D flip-flop with reset; ungated twin DG_DR_3X2.
  // ENBL is the EXOR of D and STATE, continuous as in the circuit, so data
  // that arrives while CLK is high is taken at that falling edge, like
  // DG_DR_3X2. CLKB is the gated internal clock, CLK & ENBL: two edges per
  // state change.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;

  specify
    (negedge CLK *> (QP +: D)) = (`DR_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`DR_C2Q*`DLY_MLTPLY);
    (R *> QN) = (`DR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = 0;
      ENBL = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(D or STATE)
    ENBL = (D != STATE);

  always @(CLK or ENBL)
    CLKB <= CLK & ENBL;

  always @(negedge CLK or posedge R)
    begin
      if ($time < `INIT_TIME)
        STATE <= 0;
      else if (R)
        STATE <= 0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= D;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_DER_3X2

`timescale 1ps/1fs

module DG_DS_3X2 #( parameter circuit = "sync") (D, S, CLK, QP, QN, VDD, VSS);
  input D,S,CLK;
  output QP,QN;
  input VDD,VSS;

  // Ungated twin of DG_DES_3X2 (SimLib Flip_Flops.md): CLKB, the internal
  // clock, follows CLK on every edge; STATE is the stored value.
  reg STATE;
  reg CLKB;
  integer chngs;

  specify
    (negedge CLK *> (QP +: D)) = (`DS_C2Q*`DLY_MLTPLY);
    (S *> QP) = (`DS_C2Q*`DLY_MLTPLY);
    (S *> QN) = (`DS_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = 1;
      chngs = 0;
    end

  always @(CLK or posedge S)
    begin
      if ($time < `INIT_TIME)
        begin
          STATE <= 1;
        end
      else
        begin
        if (S)
          begin
            STATE <= 1;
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

  assign QP = STATE;
  assign QN = ~STATE;

endmodule

module DG_DES_3X2 #( parameter circuit = "sync") (D, S, CLK, QP, QN, VDD, VSS);
  input D,S,CLK;
  output QP,QN;
  input VDD,VSS;

  // Self-clock-gated D flip-flop with set; ungated twin DG_DS_3X2.
  // ENBL is the EXOR of D and STATE, continuous as in the circuit, so data
  // that arrives while CLK is high is taken at that falling edge, like
  // DG_DS_3X2. CLKB is the gated internal clock, CLK & ENBL: two edges per
  // state change.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;

  specify
    (negedge CLK *> (QP +: D)) = (`DS_C2Q*`DLY_MLTPLY);
    (S *> QP) = (`DS_C2Q*`DLY_MLTPLY);
    (S *> QN) = (`DS_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = 1;
      ENBL = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(D or STATE)
    ENBL = (D != STATE);

  always @(CLK or ENBL)
    CLKB <= CLK & ENBL;

  always @(negedge CLK or posedge S)
    begin
      if ($time < `INIT_TIME)
        STATE <= 1;
      else if (S)
        STATE <= 1;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= D;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_DES_3X2

`timescale 1ps/1fs

module DG_DR_4X1 #( parameter circuit = "sync") (D, R, CP, CN, QP, VDD, VSS);
  input D,R,CP,CN;
  output QP;
  input VDD,VSS;

  reg QP;

  specify
    (negedge CP *> (QP +: D)) = (`DR_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`DR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME)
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

module DG_DS_4X2 #( parameter circuit = "sync") (D, S, CP, CN, QP, QN, VDD, VSS);
  input D,S,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP,QN;

  specify
    (negedge CP *> (QP +: D)) = (`DS_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN -: D)) = (`DS_C2Q*`DLY_MLTPLY);
    (S *> QP) = (`DS_C2Q*`DLY_MLTPLY);
    (S *> QN) = (`DS_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 1;
      QN = 0;
    end

  always @(negedge CP or posedge S)
    begin
      if ($time < `INIT_TIME)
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

module DG_DLR_5X2 #( parameter circuit = "sync") (L,D,LI,R,CP,QP,QN,VDD,VSS);
  input L,D,LI,R,CP,VDD,VSS;
  output QP,QN;

  // D flip-flop with a 2-input mux (L selects LI) and reset; ungated twin of DG_DLER_5X2.
  // On the falling edge of CP: Q <= L ? LI : D; R (high) forces Q = 0.
  // CLKB, the internal clock, follows CP on every edge; STATE is the
  // stored value; L0_IN is the next value.
  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CP, L, D, LI, R *> QP, QN) = (`DLR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (L ? LI : D);

  initial
    begin
      STATE = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(CP or posedge R)
    begin
      CLKB <= CP;          // the clock buffer runs through INIT and reset too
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
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_DLR_5X2

`timescale 1ps/1fs

module DG_DLER_5X2 #( parameter circuit = "sync") (L,D,LI,R,CP,QP,QN,VDD,VSS);
  input L,D,LI,R,CP,VDD,VSS;
  output QP,QN;

  // Self-clock-gated D flip-flop with a 2-input mux (L selects LI) and reset; ungated twin DG_DLR_5X2.
  // On the falling edge of CP: Q <= L ? LI : D; R (high) forces Q = 0.
  // L0_IN is the next value; ENBL compares it with STATE continuously, as
  // the circuit's EXOR does; CLKB = CP & ENBL, the gated internal clock.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CP, L, D, LI, R *> QP, QN) = (`DLR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (L ? LI : D);

  initial
    begin
      STATE = 0;
      ENBL = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CP or ENBL)
    CLKB <= CP & ENBL;

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME)
        STATE <= 0;
      else if (R)
        STATE <= 0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_DLER_5X2

`timescale 1ps/1fs

module DG_LR_4X2 #( parameter circuit = "sync") (L, D, R, CLK, QP, QN, VDD, VSS);
  input L,D,R,CLK;
  output QP,QN;
  input VDD,VSS;

  // Self-clock-gated LR flip-flop with initialization to D.

  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CLK, L, D, R *> QP, QN) = (`DLR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (L ? D : STATE);

  initial
    begin
      STATE = D;
      CLKB = 0;
      chngs = 0;
    end

  always @(CLK or posedge R)
    begin
      if ($time < `INIT_TIME)
        STATE <= D;
      if (R)
        begin
          STATE <= D;
        end
      else
        begin
        CLKB <= CLK;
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

endmodule // DG_LR_4X2

`timescale 1ps/1fs

module DG_LER_4X2 #( parameter circuit = "sync") (L, D, R, CLK, QP, QN, VDD, VSS);
  input L,D,R,CLK;
  output QP,QN;
  input VDD,VSS;

  // Self-clock-gated LER flip-flop with initialization to D.
  // ENBL is the EXOR of L0_IN and L1_OUT

  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CLK, L, D, R *> QP, QN) = (`DLR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (L ? D : STATE);

  initial
    begin
      STATE = D;
      ENBL = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CLK or ENBL)
    CLKB <= CLK & ENBL;

  always @(negedge CLK or posedge R)
    begin
      if ($time < `INIT_TIME)
        STATE <= D;
      else if (R)
        STATE <= D;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_LER_3X2

`timescale 1ps/1fs

module DG_JKR_4X2 #( parameter circuit = "sync") (J,K,R,CP,QP,QN,VDD,VSS);
  input J,K,R,CP,VDD,VSS;
  output QP,QN;

  // JK flip-flop with reset; ungated twin of DG_JKER_4X2 (to design).
  // On the falling edge of CP: Q <= Q ? ~K : J; R (high) forces Q = 0.
  // CLKB, the internal clock, follows CP on every edge; STATE is the
  // stored value; L0_IN is the next value.
  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CP, J, K, R *> QP, QN) = (`JKR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = STATE ? ~K : J;

  initial
    begin
      STATE = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(CP or posedge R)
    begin
      CLKB <= CP;          // the clock buffer runs through INIT and reset too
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
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_JKR_4X2

`timescale 1ps/1fs

 // DG_JKER_4X2

`timescale 1ps/1fs

module DG_JKR_5X2 #( parameter circuit = "sync") (J,K,R,CP,CN,QP,QN,VDD,VSS);
  input J,K,R,CP,CN,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CP, CN, J, K, R *> QP, QN) = (`JKR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME)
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


`timescale 1ps/1fs

module DG_JKS_4X2 #( parameter circuit = "sync") (J,K,S,CP,QP,QN,VDD,VSS);
  input J,K,S,CP,VDD,VSS;
  output QP,QN;

  // JK flip-flop with set; ungated twin of DG_JKES_4X2.
  // On the falling edge of CP: Q <= Q ? ~K : J; S (high) forces Q = 1.
  // CLKB, the internal clock, follows CP on every edge; STATE is the
  // stored value; L0_IN is the next value. A set cell starts high
  // (STATE = 1), through the INIT phase too.
  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CP, J, K, S *> QP, QN) = (`JKS_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = STATE ? ~K : J;

  initial
    begin
      STATE = 1;
      CLKB = 0;
      chngs = 0;
    end

  always @(CP or posedge S)
    begin
      CLKB <= CP;          // the clock buffer runs through INIT and reset too
      if ($time < `INIT_TIME)
        STATE <= 1;
      else if (S)
        STATE <= 1;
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

endmodule // DG_JKS_4X2


`timescale 1ps/1fs
module DG_JKES_4X2 #( parameter circuit = "sync") (J,K,S,CP,QP,QN,VDD,VSS);
  input J,K,S,CP,VDD,VSS;
  output QP,QN;

  // Self-clock-gated JK flip-flop with set; ungated twin DG_JKS_4X2.
  // On the falling edge of CP: Q <= Q ? ~K : J; S (high) forces Q = 1.
  // L0_IN is the next value; ENBL compares it with STATE continuously, as
  // the circuit's EXOR does; CLKB = CP & ENBL, the gated internal clock.
  // A set cell starts high (STATE = 1), through the INIT phase too.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CP, J, K, S *> QP, QN) = (`JKS_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = STATE ? ~K : J;

  initial
    begin
      STATE = 1;
      ENBL = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CP or ENBL)
    CLKB <= CP & ENBL;

  always @(negedge CP or posedge S)
    begin
      if ($time < `INIT_TIME)
        STATE <= 1;
      else if (S)
        STATE <= 1;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_JKES_4X2

`timescale 1ps/1fs

module DG_TLDR_5X2 #( parameter circuit = "sync") (L,D,T,R,CP,QP,QN,VDD,VSS);
  input L,D,T,R,CP,VDD,VSS;
  output QP,QN;

  // TLDR flip-flop with reset; ungated twin of DG_TLDER_5X2.
  // On the falling edge of CP: Q <= L ? D : (T ? ~STATE : STATE); R (high) forces Q = 0.
  // CLKB, the internal clock, follows CP on every edge; STATE is the
  // stored value; L0_IN is the next value.
  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CP, L, D, T, R *> QP, QN) = (`TLDR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (L ? D : (T ? ~STATE : STATE));

  initial
    begin
      STATE = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(CP or posedge R)
    begin
      CLKB <= CP;          // the clock buffer runs through INIT and reset too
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
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_TLDR_5X2

`timescale 1ps/1fs

module DG_TLDER_5X2 #( parameter circuit = "sync") (L,D,T,R,CP,QP,QN,VDD,VSS);
  input L,D,T,R,CP,VDD,VSS;
  output QP,QN;

  // Self-clock-gated TLDR flip-flop with reset; ungated twin DG_TLDR_5X2.
  // On the falling edge of CP: Q <= L ? D : (T ? ~STATE : STATE); R (high) forces Q = 0.
  // L0_IN is the next value; ENBL compares it with STATE continuously, as
  // the circuit's EXOR does; CLKB = CP & ENBL, the gated internal clock.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
     (CP, L, D, T, R *> QP, QN) = (`TLDR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (L ? D : (T ? ~STATE : STATE));

  initial
    begin
      STATE = 0;
      ENBL = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CP or ENBL)
    CLKB <= CP & ENBL;

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME)
        STATE <= 0;
      else if (R)
        STATE <= 0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_TLDER_5X2















module DG_DR_4X2 #( parameter circuit = "sync") (D,R,CP,CN,QP,QN,VDD,VSS);
  input D,R,CP,CN,VDD,VSS;
  output QP,QN;

  // D flip-flop with reset, differential clock CP/CN; ungated twin of DG_DER_4X2.
  // On the falling edge of CP: Q <= D (CN is CP's complement); R (high) forces Q = 0.
  // CLKB, the internal clock, follows CP on every edge; STATE is the
  // stored value; L0_IN is the next value.
  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CP, CN, D, R *> QP, QN) = (`DR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = D;

  initial
    begin
      STATE = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(CP or posedge R)
    begin
      CLKB <= CP;          // the clock buffer runs through INIT and reset too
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
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_DR_4X2


module DG_DER_4X2 #( parameter circuit = "sync") (D,R,CP,CN,QP,QN,VDD,VSS);
  input D,R,CP,CN,VDD,VSS;
  output QP,QN;

  // Self-clock-gated D flip-flop with reset, differential clock CP/CN; ungated twin DG_DR_4X2.
  // On the falling edge of CP: Q <= D (CN is CP's complement); R (high) forces Q = 0.
  // L0_IN is the next value; ENBL compares it with STATE continuously, as
  // the circuit's EXOR does; CLKB = CP & ENBL, the gated internal clock.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CP, CN, D, R *> QP, QN) = (`DR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = D;

  initial
    begin
      STATE = 0;
      ENBL = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CP or ENBL)
    CLKB <= CP & ENBL;

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME)
        STATE <= 0;
      else if (R)
        STATE <= 0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_DER_4X2

module DG_JKER_4X2 #( parameter circuit = "sync") (J,K,R,CP,QP,QN,VDD,VSS);
  input J,K,R,CP,VDD,VSS;
  output QP,QN;

  // Self-clock-gated JK flip-flop with reset; ungated twin DG_JKR_4X2.
  // On the falling edge of CP: Q <= Q ? ~K : J; R (high) forces Q = 0.
  // L0_IN is the next value; ENBL compares it with STATE continuously, as
  // the circuit's EXOR does; CLKB = CP & ENBL, the gated internal clock.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CP, J, K, R *> QP, QN) = (`JKR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = STATE ? ~K : J;

  initial
    begin
      STATE = 0;
      ENBL = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CP or ENBL)
    CLKB <= CP & ENBL;

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME)
        STATE <= 0;
      else if (R)
        STATE <= 0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_JKER_4X2

`timescale 1ps/1fs

module DG_JKS_5X2 #( parameter circuit = "sync") (J,K,S,CP,CN,QP,QN,VDD,VSS);
  input J,K,S,CP,CN,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, CN, J, K, S *> QP, QN) = (`JKS_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 1;
      QN = 0;
    end

  always @(negedge CP or posedge S)
    begin
      if ($time < `INIT_TIME)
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

module DG_TER_3X2 #( parameter circuit = "sync") (T,R,CP,QP,QN,VDD,VSS);
  input T,R,CP,VDD,VSS;
  output QP,QN;

  // Self-clock-gated toggle flip-flop with reset; ungated twin DG_TR_FF.
  // On the falling edge of CP: Q <= ~Q while T is high; R (high) forces
  // Q = 0. ENBL is the EXOR of the next value T ? ~STATE : STATE and
  // STATE, continuous (TER_3X2: EXOR of the toggle mux output DD and
  // L1); CLKB = CP & ENBL, the gated internal clock.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  assign L0_IN = (T ? ~STATE : STATE);

  specify
    (CP, T, R *> QP, QN) = (`TR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = 0;
      ENBL = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CP or ENBL)
    CLKB <= CP & ENBL;

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME || R)
        STATE <= 0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_TER_3X2


`timescale 1ps/1fs

module DG_TS_3X2 #( parameter circuit = "sync") (T,S,CP,QP,QN,VDD,VSS);
  input T,S,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, T, S *> QP, QN) = (`TS_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 1;
      QN = 0;
    end

  always @(negedge CP or posedge S)
    begin
      if ($time < `INIT_TIME)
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
            QP <= (T?QN:QP);
            QN <= (T?QP:QN);
          end
    end

endmodule // DG_TS_FF

`timescale 1ps/1fs

module DG_TR_FF #( parameter circuit = "sync") (T,R,CP,QP,QN,VDD,VSS);
  input T,R,CP,VDD,VSS;
  output QP,QN;

  // Toggle flip-flop with reset; ungated twin of DG_TER_3X2. On the
  // falling edge of CP: Q <= ~Q while T is high; R (high) forces Q = 0.
  // CLKB, the internal clock, follows CP on every edge; STATE is the
  // stored value.
  reg STATE;
  reg CLKB;
  integer chngs;

  specify
    (CP, T, R *> QP, QN) = (`TR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(CP)
    CLKB <= CP;

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME || R)
        STATE <= 0;
      else if (STATE != (T ? ~STATE : STATE))
        begin
          chngs = chngs + 1;
          STATE <= (T ? ~STATE : STATE);
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_TR_FF

`timescale 1ps/1fs

module DG_TDR_5X2 #( parameter circuit = "sync") (L,D,T,R,CP,QP,QN,VDD,VSS);
  input L,D,T,R,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, L, D, T, R *> QP, QN) = (`TDR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME)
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

endmodule // DG_TDR_6X2

`timescale 1ps/1fs

module DG_TDER_6X2 #(parameter circuit = "sync") (L, LI, T, R, CP, CN,
                                                   QP, QN, VDD, VSS);
  input L, LI, T, R, CP, CN, VDD, VSS;
  output QP, QN;
  wire QP, QN;

  // Self-clock-gated loadable toggle flip-flop with reset; ungated twin
  // DG_TDR_6X2 (LI = its D). ENBL compares the next value L0_IN with STATE
  // continuously, as the circuit's EXOR does; CLKB = CP & ENBL; STATE takes
  // L0_IN on the falling edge of CP.
  reg ENBL;
  reg CLKB;
  reg STATE;
  integer chngs;
  wire L0_IN;

  specify
    (CP, CN, L, LI, T, R *> QP, QN) = (`TDR_C2Q * `DLY_MLTPLY);
  endspecify

  assign L0_IN = (L ? LI : (T ? ~STATE : STATE));

  initial begin
    ENBL  = 0;
    CLKB = 0;
    STATE = 0;
    chngs = 0;
  end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CP or ENBL)
    CLKB <= CP & ENBL;

  always @(negedge CP or posedge R) begin
    if ($time < `INIT_TIME)
      STATE <= 0;
    else if (R)
      STATE <= 0;
    else if (ENBL) begin
      chngs = chngs + 1;
      STATE <= L0_IN;
    end
  end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule  // DG_TDER_6X2

`timescale 1ps/1fs
module DG_TL_FF #( parameter circuit = "sync") (L,D,TN,R,CP,QP,QN,VDD,VSS);
  input L,D,TN,R,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, L, D, TN, R *> QP, QN) = (`TDB_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME)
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

module DG_JKDER_6X2 # ( parameter circuit = "sync") (L, D, J, K, R, CP, QP, QN, VDD, VSS);
  input L, D, J, K, R, CP, VDD, VSS;
  output QP, QN;

  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (L, D, J, K, R, CP *> QP, QN) = (`JKDR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (L ? D : (STATE ? ~K : J));

  initial begin
    STATE = 0;
    ENBL = 0;
    CLKB = 0;
    chngs = 0;
  end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CP or ENBL)
    CLKB <= CP & ENBL;

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME)
        STATE <= 0;
      else if (R)
        STATE <= 0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;
endmodule

`timescale 1ps/1fs

module DG_JKDS_6X2 #( parameter circuit = "sync") (L,D,J,K,S,CP,QP,QN,VDD,VSS);
  input L,D,J,K,S,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, L, D, J, K, S *> QP, QN) = (`JKDS_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 1;
      QN = 0;
    end

  always @(negedge CP or posedge S)
    begin
      if ($time < `INIT_TIME)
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

module DG_JKDUR_7X2 # ( parameter circuit = "sync") (U, L, D, J, K, R, CP, QP, QN, VDD, VSS);
  input U, L, D, J, K, R, CP, VDD, VSS;
  output QP, QN;

  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (U, L, D, J, K, R, CP *> QP, QN) = (`JKDUR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (U ? (L ? D : (STATE ? ~K : J)) : STATE);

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

module DG_JKDEUR_7X2 # ( parameter circuit = "sync") (U, L, D, J, K, R, CP, QP, QN, VDD, VSS);
  input U, L, D, J, K, R, CP, VDD, VSS;
  output QP, QN;

  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (U, L, D, J, K, R, CP *> QP, QN) = (`JKDUR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (U ? (L ? D : (STATE ? ~K : J)) : STATE);

  initial begin
    STATE = 0;
    ENBL = 0;
    CLKB = 0;
    chngs = 0;
  end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CP or ENBL)
    CLKB <= CP & ENBL;

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME)
        STATE <= 0;
      else if (R)
        STATE <= 0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;
endmodule

`timescale 1ps/1fs

module DG_JKDUS_7X2 # ( parameter circuit = "sync") (U, L, D, J, K, S, CP, QP, QN, VDD, VSS);
  input U, L, D, J, K, S, CP, VDD, VSS;
  output QP, QN;

  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (U, L, D, J, K, S, CP *> QP, QN) = (`JKDUS_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (U ? (L ? D : (STATE ? ~K : J)) : STATE);

  initial begin
    STATE = 1;
    CLKB = 0;
    chngs = 0;
  end

  always @(CP or posedge S)
    begin
      CLKB <= CP;          // the clock buffer runs through INIT and reset too
      if ($time < `INIT_TIME)
        STATE <= 1;
      else if (S)
        STATE <= 1;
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

module DG_JKDEUS_7X2 # ( parameter circuit = "sync") (U, L, D, J, K, S, CP, QP, QN, VDD, VSS);
  input U, L, D, J, K, S, CP, VDD, VSS;
  output QP, QN;

  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (U, L, D, J, K, S, CP *> QP, QN) = (`JKDUS_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (U ? (L ? D : (STATE ? ~K : J)) : STATE);

  initial begin
    STATE = 1;
    ENBL = 0;
    CLKB = 0;
    chngs = 0;
  end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CP or ENBL)
    CLKB <= CP & ENBL;

  always @(negedge CP or posedge S)
    begin
      if ($time < `INIT_TIME)
        STATE <= 1;
      else if (S)
        STATE <= 1;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;
endmodule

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

module DG_DLEUR_6X2 # ( parameter circuit = "sync") (U, L, LI, D, R, CP, QP, QN, VDD, VSS);
  input U, L, LI, D, R, CP, VDD, VSS;
  output QP, QN;

  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (U, L, LI, D, R, CP *> QP, QN) = (`DLUR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (U ? (L ? LI : D) : STATE);

  initial begin
    STATE = 0;
    ENBL = 0;
    CLKB = 0;
    chngs = 0;
  end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CP or ENBL)
    CLKB <= CP & ENBL;

  always @(negedge CP or posedge R)
    begin
      if ($time < `INIT_TIME)
        STATE <= 0;
      else if (R)
        STATE <= 0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;
endmodule

`timescale 1ps/1fs

module DG_DLUS_6X2 #( parameter circuit = "sync") (U,L,LI,D,S,CP,QP,QN,VDD,VSS);
  input U,L,LI,D,S,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, U, L, LI, D, S *> QP, QN) = (`DLUS_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 1;
      QN = 0;
    end

  always @(negedge CP or posedge S)
    begin
      if ($time < `INIT_TIME)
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

module DG_DLUSR_7X2 #( parameter circuit = "sync") (U,L,LI,D,INIT,I_D,CLK,QP,QN,VDD,VSS);
  input U,L,LI,D,INIT,I_D,CLK,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (U,L,LI,D,INIT,I_D,CLK *> QP, QN) = (`DLUSR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = I_D;
      QN = ~I_D;
    end

  always @(negedge CLK or posedge INIT)
    begin
      if ($time < `INIT_TIME)
        begin
          QP = I_D;
          QN = ~I_D;
        end
      else
        if (INIT)
          begin
            QP <= I_D;
            QN <= ~I_D;
          end
        else
          begin
            QP <= U ? (L ? LI : D) : QP;
            QN <= U ? (L ? ~LI : ~D) : QN;
          end
    end

endmodule // DG_DLUSR_7X2

`timescale 1ps/1fs

module DG_DX_4X2 #( parameter circuit = "sync") (D,INIT,D0,CLK,QP,QN,VDD,VSS);
  input D,INIT,D0,CLK,VDD,VSS;
  output QP,QN;

  // D flip-flop with asynchronous load; ungated twin of DG_DEX_4X2.
  // On the falling edge of CLK: Q <= D; INIT (high) loads D0 (Q <= D0).
  // CLKB, the internal clock, follows CLK on every edge; STATE is the
  // stored value.
  reg STATE;
  reg CLKB;
  integer chngs;

  specify
    (CLK, D, INIT, D0 *> QP, QN) = (`DX_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = D0;
      CLKB = 0;
      chngs = 0;
    end

  always @(CLK)
    CLKB <= CLK;

  always @(negedge CLK or posedge INIT)
    begin
      if ($time < `INIT_TIME || INIT)
        STATE <= D0;
      else if (STATE != D)
        begin
          chngs = chngs + 1;
          STATE <= D;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_DX_4X2


module DG_DEX_4X2 #( parameter circuit = "sync") (D,INIT,D0,CLK,QP,QN,VDD,VSS);
  input D,INIT,D0,CLK,VDD,VSS;
  output QP,QN;

  // Self-clock-gated D flip-flop with asynchronous load; ungated twin
  // DG_DX_4X2. On the falling edge of CLK: Q <= D; INIT (high) loads D0.
  // ENBL is the EXOR of D and STATE, continuous; CLKB = CLK & ENBL, the
  // gated internal clock. The INIT load is asynchronous and not gated.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;

  specify
    (CLK, D, INIT, D0 *> QP, QN) = (`DX_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = D0;
      ENBL = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(D or STATE)
    ENBL = (D != STATE);

  always @(CLK or ENBL)
    CLKB <= CLK & ENBL;

  always @(negedge CLK or posedge INIT)
    begin
      if ($time < `INIT_TIME || INIT)
        STATE <= D0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= D;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_DEX_4X2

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

module DG_DEUX_5X2 # ( parameter circuit = "sync") (U, D, INIT, D0, CLK, QP, QN, VDD, VSS);
  input U, D, INIT, D0, CLK, VDD, VSS;
  output QP, QN;

  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (U, D, INIT, D0, CLK *> QP, QN) = (`DLUR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (U ? D : STATE);

  initial begin
    STATE = 0;
    ENBL = 0;
    CLKB = 0;
    chngs = 0;
  end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CLK or ENBL)
    CLKB <= CLK & ENBL;

  always @(negedge CLK or posedge INIT)
    begin
      if ($time < `INIT_TIME)
        STATE <= D0;
      else if (INIT)
        STATE <= D0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;
endmodule

`timescale 1ps/1fs

module DG_DLUX_7X2 # ( parameter circuit = "sync") (U, L, LI, D, INIT, D0, CLK, QP, QN, VDD, VSS);
  input U, L, LI, D, INIT, D0, CLK, VDD, VSS;
  output QP, QN;

  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (U, L, LI, D, INIT, D0, CLK *> QP, QN) = (`DLUR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (U ? (L ? LI : D) : STATE);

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

module DG_DLEUX_7X2 # ( parameter circuit = "sync") (U, L, LI, D, INIT, D0, CLK, QP, QN, VDD, VSS);
  input U, L, LI, D, INIT, D0, CLK, VDD, VSS;
  output QP, QN;

  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (U, L, LI, D, INIT, D0, CLK *> QP, QN) = (`DLUR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (U ? (L ? LI : D) : STATE);

  initial begin
    STATE = 0;
    ENBL = 0;
    CLKB = 0;
    chngs = 0;
  end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CLK or ENBL)
    CLKB <= CLK & ENBL;

  always @(negedge CLK or posedge INIT)
    begin
      if ($time < `INIT_TIME)
        STATE <= D0;
      else if (INIT)
        STATE <= D0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;
endmodule

`timescale 1ps/1fs

module DG_TDUR_6X2 #( parameter circuit = "sync") (U,L,D,T,R,CLK,QP,QN,VDD,VSS);
  input U,L,D,T,R,CLK,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CLK, U, L, D, T, R *> QP, QN) = (`JKDUR_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CLK or posedge R)
    begin
      if ($time < `INIT_TIME)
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

module DG_DUR_4X2 #( parameter circuit = "sync") (U,D,R,CLK,QP,QN,VDD,VSS);
  input U,D,R,CLK,VDD,VSS;
  output QP,QN;

  // D flip-flop with update enable U and reset; ungated twin of DG_DEUR_4X2.
  // On the falling edge of CLK: Q <= U ? D : Q (U = 0 holds); R (high) forces Q = 0.
  // CLKB, the internal clock, follows CLK on every edge; STATE is the
  // stored value; L0_IN is the next value.
  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CLK, U, D, R *> QP, QN) = (`JKDUR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (U ? D : STATE);

  initial
    begin
      STATE = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(CLK or posedge R)
    begin
      CLKB <= CLK;          // the clock buffer runs through INIT and reset too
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
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_DUR_4X2

`timescale 1ps/1fs

module DG_DEUR_4X2 #( parameter circuit = "sync") (U,D,R,CLK,QP,QN,VDD,VSS);
  input U,D,R,CLK,VDD,VSS;
  output QP,QN;

  // Self-clock-gated D flip-flop with update enable U and reset; ungated twin DG_DUR_4X2.
  // On the falling edge of CLK: Q <= U ? D : Q (U = 0 holds); R (high) forces Q = 0.
  // L0_IN is the next value; ENBL compares it with STATE continuously, as
  // the circuit's EXOR does; CLKB = CLK & ENBL, the gated internal clock.
  // With U low the next value is STATE, so ENBL = U & (D != STATE)
  // and the internal clock is fully quiet.
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (CLK, U, D, R *> QP, QN) = (`JKDUR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = (U ? D : STATE);

  initial
    begin
      STATE = 0;
      ENBL = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(CLK or ENBL)
    CLKB <= CLK & ENBL;

  always @(negedge CLK or posedge R)
    begin
      if ($time < `INIT_TIME)
        STATE <= 0;
      else if (R)
        STATE <= 0;
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;

endmodule // DG_DEUR_4X2

`timescale 1ps/1fs

module DG_DR_DIFF #( parameter circuit = "sync") (DP, DN, R, CP, CN, QP, QN, VDD, VSS);
  input DP,DN,R,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP;
  wire QN;
  assign QN = ~QP;

  specify
    (CP, CN, DP, DN, R *> QP, QN) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (negedge CP *> (QP +: DP)) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN -: DP)) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (negedge CP *> (QP +: DN)) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN -: DN)) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (R *> QN) = (`DRDIFF_C2Q*`DLY_MLTPLY);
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
      else if ($time < `INIT_TIME)
        begin
          QP = 0;
        end
      else
        QP <= DP;
    end

endmodule // DG_DR_DIFF

`timescale 1ps/1fs

module DG_DRC_DIFF #( parameter circuit = "sync") (DP, DN, RP, RN, CP, CN, QP, QN, VDD, VSS);
  input DP,DN,RP, RN,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP;
  wire QN;
  assign QN = ~QP;

  specify
    (CP, CN, DP, DN, RP, RN *> QP, QN) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (negedge CP *> (QP +: DP)) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN -: DP)) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (negedge CP *> (QP +: DN)) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN -: DN)) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (RP *> QP) = (`DRDIFF_C2Q*`DLY_MLTPLY);
    (RP *> QN) = (`DRDIFF_C2Q*`DLY_MLTPLY);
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
      else if ($time < `INIT_TIME)
        begin
          QP = 0;
        end
      else
        QP <= DP;
    end

endmodule // DG_DRC_DIFF

`timescale 1ps/1fs

module DG_D_DIFF #( parameter circuit = "sync") (DP, DN, CP, CN, QP, QN, VDD, VSS);
  input DP,DN,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP;
  reg QN;


  specify
    (CP, CN, DP, DN *> QP, QN) = (`DDIFF_C2Q*`DLY_MLTPLY);
    (negedge CP *> (QP +: DP)) = (`DDIFF_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN -: DP)) = (`DDIFF_C2Q*`DLY_MLTPLY);
    (negedge CP *> (QP +: DN)) = (`DDIFF_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN -: DN)) = (`DDIFF_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CP)
    begin
      if ($time < `INIT_TIME)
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

module DG_MX_2X1 #( parameter circuit = "async") (
  input wire [1:0] S,
  input wire [1:0] D,
  output wire OUT,
  input wire VDD,VSS
);
  // S, D are buses to match the symbol, which connects by position;
  // VDD,VSS last. ANSI header: parse_ast.py does not handle a width on
  // a separate `input [1:0] S;` declaration: no .mod file is written then.

  assign #(`MX_2X1 * `DLY_MLTPLY)
         OUT = (S[0] == 1) ? D[0] : 1'BZ,
         OUT = (S[1] == 1) ? D[1] : 1'BZ;
endmodule

`timescale 1ps/1fs

module DG_MX_4X1 #( parameter circuit = "async") (
  input wire [3:0] S,
  input wire [3:0] D,
  output wire OUT,
  input wire VDD,VSS
);
  // S, D are buses to match the symbol, which connects by position;
  // VDD,VSS last. ANSI header: parse_ast.py does not handle a width on
  // a separate `input [3:0] S;` declaration: no .mod file is written then.

  assign #(`MX_4X1 * `DLY_MLTPLY)
         OUT = (S[0] == 1) ? D[0] : 1'BZ,
         OUT = (S[1] == 1) ? D[1] : 1'BZ,
         OUT = (S[2] == 1) ? D[2] : 1'BZ,
         OUT = (S[3] == 1) ? D[3] : 1'BZ;
endmodule

`timescale 1ps/1fs

module DG_MX_8X1 #( parameter circuit = "async") (
  input wire [7:0] S,
  input wire [7:0] D,
  output wire OUT,
  input wire VDD,VSS
);

  assign #(`MX_8X1 * `DLY_MLTPLY)
         OUT = (S[0] == 1) ? D[0] : 1'BZ,
         OUT = (S[1] == 1) ? D[1] : 1'BZ,
         OUT = (S[2] == 1) ? D[2] : 1'BZ,
         OUT = (S[3] == 1) ? D[3] : 1'BZ,
         OUT = (S[4] == 1) ? D[4] : 1'BZ,
         OUT = (S[5] == 1) ? D[5] : 1'BZ,
         OUT = (S[6] == 1) ? D[6] : 1'BZ,
         OUT = (S[7] == 1) ? D[7] : 1'BZ;
endmodule

`timescale 1ps/1fs

module DG_EMX_4X1 #( parameter circuit = "async") (
  input wire ENBL,
  input wire [3:0] S,
  input wire [3:0] D,
  output wire OUT,
  input wire VDD,VSS
);
  // S, D are buses to match the symbol, which connects by position;
  // VDD,VSS last. ANSI header: parse_ast.py does not handle a width on
  // a separate `input [3:0] S;` declaration: no .mod file is written then.

  assign #(`EMX_4X1 * `DLY_MLTPLY)
         OUT = (ENBL == 1) ? ((S[0] == 1) ? D[0] : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S[1] == 1) ? D[1] : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S[2] == 1) ? D[2] : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S[3] == 1) ? D[3] : 1'BZ) : 1'B0;
endmodule

`timescale 1ps/1fs

module KM_EMX_4X1 #( parameter circuit = "async") (
  input wire ENBL,
  input wire [3:0] S,
  input wire [3:0] D,
  output wire OUT,
  input wire VDD,VSS
);
  // S, D are buses to match the symbol, which connects by position;
  // VDD,VSS last. ANSI header: parse_ast.py does not handle a width on
  // a separate `input [3:0] S;` declaration: no .mod file is written then.

  assign #(`EMX_4X1 * `DLY_MLTPLY)
         OUT = (ENBL == 1) ? ((S[0] == 1) ? D[0] : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S[1] == 1) ? D[1] : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S[2] == 1) ? D[2] : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S[3] == 1) ? D[3] : 1'BZ) : 1'B0;
endmodule

`timescale 1ps/1fs

module DG_TDUX_7X2 #( parameter circuit = "sync") (U,L,D,T,Q0,INIT,CLK,QP,QN,VDD,VSS);
  input U,L,D,T,Q0,INIT,CLK,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (U,L,D,T,Q0,INIT,CLK *> QP, QN) = (`TDUX_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CLK or posedge INIT)
    begin
      if ($time < `INIT_TIME)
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

module DG_JKDUX_8X2 #( parameter circuit = "sync") (U,L,D,J,K,Q0,INIT,CLK,QP,QN,VDD,VSS);
  input U,L,D,J,K,Q0,INIT,CLK,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (U,L,D,J,K,Q0,INIT,CLK *> QP, QN) = (`JKDUX_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = 0;
      QN = 1;
    end

  always @(negedge CLK or posedge INIT)
    begin
      if ($time < `INIT_TIME)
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

module DG_NAB_C2 #( parameter circuit = "async") (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`NAB_C2 * `DLY_MLTPLY) OUT = ~(A & B | C);

endmodule

`timescale 1ps/1fs

module DG_NAB_AC #( parameter circuit = "async") (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`NAB_AC * `DLY_MLTPLY) OUT = ~(A & (B | C));

endmodule

`timescale 1ps/1fs

module DG_NABC_ABD #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NABC_ABD * `DLY_MLTPLY) OUT = ~(A & B & (C | D));

endmodule

`timescale 1ps/1fs

module DG_NA_BC_BD #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NA_BC_BD * `DLY_MLTPLY) OUT = ~(A | (B & (C | D)));

endmodule

`timescale 1ps/1fs

module DG_NAC_AD_BC_BD #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NAC_AD_BC_BD * `DLY_MLTPLY) OUT = ~((A | B) & (C | D));

endmodule

`timescale 1ps/1fs

module DG_NA_BCD #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NA_BCD * `DLY_MLTPLY) OUT = ~(A | (B & C & D));

endmodule

`timescale 1ps/1fs

module DG_NAB_CDA_CDB #( parameter circuit = "async") (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NAB_CDA_CDB * `DLY_MLTPLY) OUT = ~((A & B) | ((A | B) & C & D));

endmodule

`timescale 1ps/1fs

module DG_NAB_AC_BC #( parameter circuit = "async") (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`NAB_AC_BC * `DLY_MLTPLY) OUT = ~(A & (B | C) | (B & C));

endmodule

`timescale 1ps/1fs

module DG_NA_BC #( parameter circuit = "async") (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`NA_BC * `DLY_MLTPLY) OUT = ~(A | (B & C));

endmodule

`timescale 1ps/1fs

module DG_PRGT4 #( parameter circuit = "async") (
  input wire [3:0] A,
  input wire [3:0] B,
  output wire P,
  input wire VDD,VSS
);

  assign #(`PRGT4 * `DLY_MLTPLY) P = (A[0] | B[0]) & (A[1] | B[1]) & (A[2] | B[2]) & (A[3] | B[3]);

endmodule

`timescale 1ps/1fs

module DG_PRPA #( parameter circuit = "async") (
  input wire [3:0] A,
  input wire B0,
  output wire P,
  input wire VDD,VSS
);

  assign #(`PRPA * `DLY_MLTPLY) P = (A[0] | B0) & A[1] & A[2] & A[3];

endmodule

`timescale 1ps/1fs

module DG_PRPB #( parameter circuit = "async") (
  input wire [3:0] A,
  output wire P,
  input wire VDD,VSS
);

  assign #(`PRPB * `DLY_MLTPLY) P = A[0] & A[1] & A[2] & A[3];

endmodule

module DG_PRPF #( parameter circuit = "async") (
  input wire [3:0] A,
  input wire B7,
  output wire P,
  input wire VDD,VSS
);

  assign #(`PRPA * `DLY_MLTPLY) P = (A[3] | B7) & A[0] & A[1] & A[2];

endmodule

`timescale 1ps/1fs

module DG_TILO #( parameter circuit = "async") (OUT,VDD,VSS);
  input VDD,VSS;
  output OUT;

  assign OUT = 0;

endmodule

`timescale 1ps/1fs

module DG_TIHI #( parameter circuit = "async") (OUT,VDD,VSS);
  input VDD,VSS;
  output OUT;

  assign OUT = 1;

endmodule

`timescale 1ps/1fs

module DG_DMMY #( parameter circuit = "async") (VDD,VSS);
  input VDD,VSS;
endmodule
