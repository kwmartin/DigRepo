
`define DLY_MLTPLY 1.0 // CHANGE FOR DIFFERENT TECHNOLOGIES
`define INIT_TIME 200 // THE TIME TO HOLD THE initialVALUES OF FLIP FLOPS TO HELP RESOLVE VALUES

// `include "TECH_DIG.inc"
`include "TECH_DIG.inc"

`timescale 1ps/1fs
module DG_INV #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV1 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV1 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV1 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule


`timescale 1ps/1fs
module DG_INV1_1X1 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV1 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV2 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV2 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV2_1X1 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV2 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV4 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV4 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV4_1X1 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV4 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV6 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV6 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV6_1X1 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV6 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV8 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV8 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV8_1X1 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV8 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV16 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV16 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_INV20 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  not #(`INV20 * `DLY_MLTPLY) inv1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_BUF1_1X1 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  buf #(`BUF1 * `DLY_MLTPLY) bfr1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_BUF2_1X1 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  buf #(`BUF2 * `DLY_MLTPLY) bfr1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_BUF4_1X1 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  buf #(`BUF4 * `DLY_MLTPLY) bfr1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_BUF6_1X1 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  buf #(`BUF6 * `DLY_MLTPLY) bfr1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_BUF8_1X1 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  buf #(`BUF8 * `DLY_MLTPLY) bfr1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_BUF16_1X1 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  buf #(`BUF16 * `DLY_MLTPLY) bfr1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_BUF20_1X1 #( parameter circuit="async" ) (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  buf #(`BUF20 * `DLY_MLTPLY) bfr1 (OUT,IN);

endmodule

`timescale 1ps/1fs
module DG_NAND1_2X1 #( parameter circuit="async" ) (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`NAND1_2 * `DLY_MLTPLY) OUT = ~(A & B);

endmodule

`timescale 1ps/1fs
module DG_NAND2_2X1 #( parameter circuit="async" ) (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`NAND2_2 * `DLY_MLTPLY) OUT = ~(A & B);

endmodule

`timescale 1ps/1fs
module DG_NAND1_3X1 #( parameter circuit="async" ) (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`NAND1_3 * `DLY_MLTPLY) OUT = ~(A & B &C);

endmodule

`timescale 1ps/1fs
module DG_NAND2_3X1 #( parameter circuit="async" ) (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`NAND2_3 * `DLY_MLTPLY) OUT = ~(A & B &C);

endmodule

`timescale 1ps/1fs
module DG_NAND1_4X1 #( parameter circuit="async" ) (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NAND1_4 * `DLY_MLTPLY) OUT = ~(A & B & C & D);

endmodule

`timescale 1ps/1fs
module DG_NAND2_4X1 #( parameter circuit="async" ) (A,B,C,D,OUT,VDD,VSS);

  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NAND1_4 * `DLY_MLTPLY) OUT = ~(A & B & C & D);

endmodule

`timescale 1ps/1fs
module DG_AND2_2X1 #( parameter circuit="async" ) (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`AND2_2 * `DLY_MLTPLY) OUT = (A & B);

endmodule

`timescale 1ps/1fs
module DG_AND4_2X1 #( parameter circuit="async" ) (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`AND4_2 * `DLY_MLTPLY) OUT = (A & B);

endmodule

`timescale 1ps/1fs
module DG_AND2_3X1 #( parameter circuit="async" ) (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`AND2_3 * `DLY_MLTPLY) OUT = (A & B & C);

endmodule

`timescale 1ps/1fs
module DG_AND4_3X1 #( parameter circuit="async" ) (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`AND4_3 * `DLY_MLTPLY) OUT = (A & B & C);

endmodule

`timescale 1ps/1fs
module DG_AND2_4X1 #( parameter circuit="async" ) (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`AND2_4 * `DLY_MLTPLY) OUT = A & B & C & D;

endmodule

`timescale 1ps/1fs
module DG_AND4_4X1 #( parameter circuit="async" ) (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`AND4_4 * `DLY_MLTPLY) OUT = A & B & C & D;

endmodule

`timescale 1ps/1fs
module DG_NOR1_2X1 #( parameter circuit="async" ) (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`NOR1_2 * `DLY_MLTPLY) OUT = ~(A | B);

endmodule

`timescale 1ps/1fs
module DG_NOR2_2X1 #( parameter circuit="async" ) (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`NOR2_2 * `DLY_MLTPLY) OUT = ~(A | B);

endmodule

`timescale 1ps/1fs
module DG_NOR1_3X1 #( parameter circuit="async" ) (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`NOR1_3 * `DLY_MLTPLY) OUT = ~(A | B | C);

endmodule

`timescale 1ps/1fs
module DG_OR2_2X1 #( parameter circuit="async" ) (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`OR2_2 * `DLY_MLTPLY) OUT = (A | B);

endmodule

`timescale 1ps/1fs
module DG_OR4_2X1 #( parameter circuit="async" ) (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`OR4_2 * `DLY_MLTPLY) OUT = (A | B);

endmodule

`timescale 1ps/1fs
module DG_OR2_3X1 #( parameter circuit="async" ) (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`OR2_3 * `DLY_MLTPLY) OUT = (A | B | C);

endmodule

`timescale 1ps/1fs
module DG_OR4_3X1 #( parameter circuit="async" ) (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`OR4_3 * `DLY_MLTPLY) OUT = (A | B | C);

endmodule

`timescale 1ps/1fs
module DG_EXOR1_2X1 #( parameter circuit="async" ) (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`EXOR1 * `DLY_MLTPLY) OUT = A & ~B | ~A & B;

endmodule

`timescale 1ps/1fs
module DG_EXNOR1_2X1 #( parameter circuit="async" ) (A,B,OUT,VDD,VSS);
  input A,B,VDD,VSS;
  output OUT;

  assign #(`EXNOR1 * `DLY_MLTPLY) OUT = A & B | ~A & ~B;

endmodule

`timescale 1ps/1fs
module DG_MX1_3X1 #( parameter circuit="async" ) (S,A,B,OUT,VDD,VSS);
  input S,A,B,VDD,VSS;
  output OUT;

  assign #(`MX1 * `DLY_MLTPLY) OUT = S & A | ~S & B;

endmodule

`timescale 1ps/1fs
module DG_MX2_3X1 #( parameter circuit="async" ) (S,A,B,OUT,VDD,VSS);
  input S,A,B,VDD,VSS;
  output OUT;

  assign #(`MX2 * `DLY_MLTPLY) OUT = S & A | ~S & B;

endmodule

`timescale 1ps/1fs
module DG_MX4_3X1 #( parameter circuit="async" ) (S,A,B,OUT,VDD,VSS);
  input S,A,B,VDD,VSS;
  output OUT;

  assign #(`MX4 * `DLY_MLTPLY) OUT = S & A | ~S & B;

endmodule

`timescale 1ps/1fs
module DG_MXN1_3X1 #( parameter circuit="async" ) (S,A,B,OUT,VDD,VSS);
  input S,A,B,VDD,VSS;
  output OUT;

  assign #(`MXN1 * `DLY_MLTPLY) OUT = S & ~A | ~S & ~B;

endmodule

`timescale 1ps/1fs
module DG_MXN2_3X1 #( parameter circuit="async" ) (S,A,B,OUT,VDD,VSS);
  input S,A,B,VDD,VSS;
  output OUT;

  assign #(`MXN2 * `DLY_MLTPLY) OUT = S & ~A | ~S & ~B;

endmodule

`timescale 1ps/1fs
module DG_SNGL2DIFF_1X2 #( parameter circuit="async" ) (IN,OUTP,OUTN,VDD,VSS);
  input IN,VDD,VSS;
  output OUTP,OUTN;
  wire OUTP,OUTN;

  // assign #(0 * `DLY_MLTPLY) P =  IN;
  assign #(20 * `DLY_MLTPLY) OUTP =  IN;
  assign #(20 * `DLY_MLTPLY) OUTN = ~IN;
  // buf BF1 (OUTP,IN);
  // not INV1 (OUTN,IN);

endmodule

`timescale 1ps/1fs
module DG_S2DIFF_1X2 #( parameter circuit="async" ) (IN,OUTP,OUTN,VDD,VSS);
  input IN,VDD,VSS;
  output OUTP,OUTN;
  wire OUTP,OUTN;

  // assign #(0 * `DLY_MLTPLY) P =  IN;
  assign #(20 * `DLY_MLTPLY) OUTP =  IN; // not CHECKED BY SIMULATION
  assign #(20 * `DLY_MLTPLY) OUTN = ~IN;

endmodule // OF DG_S2DIFF

`timescale 1ps/1fs
module DG_SE2DIFF_1X2 #( parameter circuit="async" ) (IN,ENBL,OUTP,OUTN,VDD,VSS);
  input IN,ENBL,VDD,VSS;
  output OUTP,OUTN;
  wire OUTP,OUTN;

  // assign #(0 * `DLY_MLTPLY) P =  IN;
  assign #(20 * `DLY_MLTPLY) OUTP = ENBL == 1 ? IN : 0; // not CHECKED BY SIMULATION
  assign #(20 * `DLY_MLTPLY) OUTN = ENBL == 1 ? ~IN : 1;

endmodule // OF DG_SE2DIFF

`timescale 1ps/1fs
module DG_DIFF_BFR #( parameter circuit="async" ) (DP,DN,OP,ON,VDD,VSS);
  input DP,DN,VDD,VSS;
  output OP,ON;

  assign #(20 * `DLY_MLTPLY) OP = DP;
  assign #(20 * `DLY_MLTPLY) ON = DN;

endmodule

`timescale 1ps/1fs
module DG_DFLP_R_3X1 #( parameter circuit="sync" ) (D,R,CP,CN,QP,QN,VDD,VSS);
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
module DG_LTCHR_DIFF #( parameter circuit="sync" ) (DP,DN,R,CP,CN,QP,QN,VDD,VSS);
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

module DG_L_DIFF #( parameter circuit="sync" ) (DP,DN,CP,CN,QP,QN,VDD,VSS);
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

module DG_LR_DIFF #( parameter circuit="sync" ) (DP,DN,R,CP,CN,QP,QN,VDD,VSS);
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

module DG_LR6X2_DIFF #( parameter circuit="sync" ) (DP,DN,RP,RN,CP,CN,QP,QN,VDD,VSS);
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

module FADDR_3X2 #( parameter circuit="async" ) (CIN,A,B,SUM,COUT,VDD,VSS);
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

module HADDR_2X2 #( parameter circuit="async" ) (CIN,A,SUM,COUT,VDD,VSS);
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

module HADDRA #( parameter circuit="async" ) (CIN,A,SUM,COUT,VDD,VSS);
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

module HADDRB #( parameter circuit="async" ) (CIN,A,SUM,COUT,VDD,VSS);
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

module HADDRC #( parameter circuit="async" ) (CIN,A,ZERO,SUM,COUT,VDD,VSS);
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

module DG_LTCH_3X1 #( parameter circuit="sync" ) (D,CP,CN,QP,VDD,VSS);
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

module DG_LTCHR_3X1 #( parameter circuit="sync" ) (D,R,CLK,QP,VDD,VSS);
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

module DG_LTCHS_3X1 #( parameter circuit="sync" ) (D,S,CLK,QP,VDD,VSS);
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

module DG_LTCHR_4X1 #( parameter circuit="sync" ) (D,R,CP,CN,QP,VDD,VSS);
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
          STR <= #(`L2_C2Q*`DLY_MLTPLY) 0;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(`L2_C2Q*`DLY_MLTPLY) D;
        end
    end

  always @(D or CP or CN)
    begin
      if (R)
        begin
          STR <= #(`L2_C2Q*`DLY_MLTPLY) 0;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(`L2_C2Q*`DLY_MLTPLY) D;
        end
    end

  assign QP = STR;

endmodule

`timescale 1ps/1fs
module DG_LTCHS_4X1 #( parameter circuit="sync" ) (D,S,CP,CN,QP,VDD,VSS);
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
module DG_LTCHSN_4X1 #( parameter circuit="sync" ) (D,SN,CP,CN,QP,VDD,VSS);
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

          STR <= #(`L4_C2Q*`DLY_MLTPLY) 1;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(`L4_C2Q*`DLY_MLTPLY) D;
        end
    end

  always @(D or CP or CN)
    begin
      if (~S_N)
        begin
          STR <= #(`L4_C2Q*`DLY_MLTPLY) 1;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(`L4_C2Q*`DLY_MLTPLY) D;
        end
    end

  assign QP = STR;

endmodule

`timescale 1ps/1fs

module DG_LTCHSN_6X1 #( parameter circuit="sync" ) (D,SN,INIT,INITN,CP,CN,QP,VDD,VSS);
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
      STR <= #(`L5_C2Q*`DLY_MLTPLY) ~SN;
    end

  always @(D or CP or CN)
    begin
      if (INIT)
        begin
          STR <= #(`L5_C2Q*`DLY_MLTPLY) ~SN;
        end
      else
        begin
          if (CP & ~CN)
            STR <= #(`L5_C2Q*`DLY_MLTPLY) D;
        end
    end

  assign QP = STR;

endmodule

`timescale 1ps/1fs

module DG_LTCHSN_5X1 #( parameter circuit="sync" ) (D,SN,INIT,CP,CN,QP,VDD,VSS);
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

module DG_DVD2_2X1 #( parameter circuit="sync" ) (CP,CN,QP,VDD,VSS);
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

module DG_DVD2_DIFF #( parameter circuit="sync" ) (CP,CN,QP,QN,VDD,VSS);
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

module DG_DFFR_3X2 #( parameter circuit="sync" ) (D, R, CP, QP, QN, VDD, VSS);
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

module DG_DFFCP_3X2 #( parameter circuit="sync" ) (D, R, CP, QP, QN, VDD, VSS);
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

module DG_DFFR_4X2 #( parameter circuit="sync" ) (D, R, CP, CN, QP, QN, VDD, VSS);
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

module DG_D_3X2 #( parameter circuit="sync" ) (D, CP, CN, QP, QN, VDD, VSS);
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

module DG_RG_2X1 #( parameter circuit="sync" ) (D, CLK, QP, VDD, VSS);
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

module DG_RG_3X1 #( parameter circuit="sync" ) (D, R, CLK, QP, VDD, VSS);
  input D,R, CLK;
  output QP;
  input VDD,VSS;

  reg STATE;

  specify
    (negedge CLK *> (QP +: D)) = (`RG_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`RG_C2Q*`DLY_MLTPLY);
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

endmodule // DG_RG_3X1

`timescale 1ps/1fs

module DG_DR_3X1 #( parameter circuit="sync" ) (D, R, CLK, QP, VDD, VSS);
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

endmodule // DG_DR_3X2

`timescale 1ps/1fs

module DG_DR_3X2 #( parameter circuit="sync" ) (D, R, CLK, QP, QN, VDD, VSS);
  input D,R,CLK;
  output QP,QN;
  input VDD,VSS;

  reg STATE;

  specify
    (negedge CLK *> (QP +: D)) = (`DR_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`DR_C2Q*`DLY_MLTPLY);
    (R *> QN) = (`DR_C2Q*`DLY_MLTPLY);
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
  assign QN = ~STATE;

endmodule // DG_DR_3X2

`timescale 1ps/1fs

module DG_DS_3X2 #( parameter circuit="sync" ) (D, S, CLK, QP, QN, VDD, VSS);
  input D,S,CLK;
  output QP,QN;
  input VDD,VSS;

  reg STATE;

  specify
    (negedge CLK *> (QP +: D)) = (`DS_C2Q*`DLY_MLTPLY);
    (S *> QP) = (`DS_C2Q*`DLY_MLTPLY);
    (S *> QN) = (`DS_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      STATE = 1;
    end

  always @(negedge CLK or posedge S)
    begin
      if ($time < `INIT_TIME)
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

module DG_DR_4X1 #( parameter circuit="sync" ) (D, R, CP, CN, QP, VDD, VSS);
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

module DG_DR_4X2 #( parameter circuit="sync" ) (D, R, CP, CN, QP, QN, VDD, VSS);
  input D,R,CP,CN;
  output QP,QN;
  input VDD,VSS;

  reg QP,QN;

  specify
    (negedge CP *> (QP +: D)) = (`DR_C2Q*`DLY_MLTPLY);
    (posedge CN *> (QN -: D)) = (`DR_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`DR_C2Q*`DLY_MLTPLY);
    (R *> QN) = (`DR_C2Q*`DLY_MLTPLY);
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

module DG_DS_4X2 #( parameter circuit="sync" ) (D, S, CP, CN, QP, QN, VDD, VSS);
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

module DG_DLR_5X2 #( parameter circuit="sync" ) (L,D1,D2,R,CP,QP,QN,VDD,VSS);
  input L,D1,D2,R,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, L, D1, D2, R *> QP, QN) = (`DLR_C2Q*`DLY_MLTPLY);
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
            QP <= L ? D2 : D1;
            QN <= L ? ~D2 : ~D1;
          end
    end

endmodule // DG_DLR_5X2

`timescale 1ps/1fs

module DG_JKR_4X2 #( parameter circuit="sync" ) (J,K,R,CP,QP,QN,VDD,VSS);
  input J,K,R,CP,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CP, J, K, R *> QP, QN) = (`JKR_C2Q*`DLY_MLTPLY);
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

endmodule // DG_JKR_4X2

`timescale 1ps/1fs

module DG_JKR_5X2 #( parameter circuit="sync" ) (J,K,R,CP,CN,QP,QN,VDD,VSS);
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

module DG_JKS_4X2 #( parameter circuit="sync" ) (J,K,S,CP,QP,QN,VDD,VSS);
  input J,K,S,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, J, K, S *> QP, QN) = (`JKS_C2Q*`DLY_MLTPLY);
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

module DG_JKS_5X2 #( parameter circuit="sync" ) (J,K,S,CP,CN,QP,QN,VDD,VSS);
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

module DG_TR_3X2 #( parameter circuit="sync" ) (T,R,CP,QP,QN,VDD,VSS);
  input T,R,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, T, R *> QP, QN) = (`TR_C2Q*`DLY_MLTPLY);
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
            QP <= (T?QN:QP);
            QN <= (T?QP:QN);
          end
    end

endmodule // DG_TR_FF


`timescale 1ps/1fs

module DG_TS_3X2 #( parameter circuit="sync" ) (T,S,CP,QP,QN,VDD,VSS);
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

module DG_TR_FF #( parameter circuit="sync" ) (T,R,CP,QP,QN,VDD,VSS);
  input T,R,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, T, R *> QP, QN) = (`TR_C2Q*`DLY_MLTPLY);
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
            QP <= (T?QN:QP);
            QN <= (T?QP:QN);
          end
    end

endmodule // DG_TR_FF

`timescale 1ps/1fs

module DG_TDR_5X2 #( parameter circuit="sync" ) (L,D,T,R,CP,QP,QN,VDD,VSS);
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

module DG_TDR_6X2 #( parameter circuit="sync" ) (L,D,T,R,CP,CN,QP,QN,VDD,VSS);
  input L,D,T,R,CP,CN,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, CN, L, D, T, R *> QP, QN) = (`TDR_C2Q*`DLY_MLTPLY);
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

endmodule // DG_TDR_6X2

`timescale 1ps/1fs

module DG_TL_FF #( parameter circuit="sync" ) (L,D,TN,R,CP,QP,QN,VDD,VSS);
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

module DG_TLDR_5X2 #( parameter circuit = "sync") (L,D,T,R,CP,QP,QN,VDD,VSS);
  input L,D,T,R,CP,VDD,VSS;
  output QP,QN;

  // TLDR flip-flop with reset; ungated twin of DG_TLDER_5X2 (to design).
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

  assign L0_IN = ~(L ? D : (T ? ~STATE : STATE));

  initial
    begin
      STATE = 0;
      CLKB = 0;
      chngs = 0;
    end

  always @(CP or posedge R)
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
          CLKB <= CP;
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
     (CP, L, D, T, R *> QP, QN) = (`TLDR_C2Q*`DLY_MLTPLY);
  endspecify

  assign L0_IN = ~(L ? D : (T ? ~STATE : STATE));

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

`timescale 1ps/1fs

module DG_JKDR_6X2 #( parameter circuit="sync" ) (L,D,J,K,R,CP,QP,QN,VDD,VSS);
  input L,D,J,K,R,CP,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CP, L, D, J, K, R *> QP, QN) = (`JKDR_C2Q*`DLY_MLTPLY);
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
            QP <= L ? D : (QP?~K:J);
            QN <= L ? ~D : (QP?K:~J);
          end
    end

endmodule

`timescale 1ps/1fs

module DG_JKDS_6X2 #( parameter circuit="sync" ) (L,D,J,K,S,CP,QP,QN,VDD,VSS);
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

module DG_JKDUR_7X2 #( parameter circuit="sync" ) (U,L,D,J,K,R,CP,QP,QN,VDD,VSS);
  input U,L,D,J,K,R,CP,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CP, U, L, D, J, K, R *> QP, QN) = (`JKDUR_C2Q*`DLY_MLTPLY);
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
            QP <= U ? (L ? D : (QP?~K:J)) : QP;
            QN <= U ? (L ? ~D : (QP?K:~J)) : QN;
          end
    end

endmodule

`timescale 1ps/1fs

module DG_JKDUS_7X2 #( parameter circuit="sync" ) (U,L,D,J,K,S,CP,QP,QN,VDD,VSS);
  input U,L,D,J,K,S,CP,VDD,VSS;
  output QP,QN;
  reg QP,QN;

  specify
    (CP, U, L, D, J, K, S *> QP, QN) = (`JKDUS_C2Q*`DLY_MLTPLY);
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
            QP <= U ? (L ? D : (QP?~K:J)) : QP;
            QN <= U ? (L ? ~D : (QP?K:~J)) : QN;
          end
    end

endmodule

`timescale 1ps/1fs

module DG_DLUR_6X2 #( parameter circuit="sync" ) (U,L,LI,D,R,CP,QP,QN,VDD,VSS);
  input U,L,LI,D,R,CP,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CP, U, L, LI, D, R *> QP, QN) = (`DLUR_C2Q*`DLY_MLTPLY);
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
            QP <= U ? (L ? LI : D) : QP;
            QN <= U ? (L ? ~LI : ~D) : QN;
          end
    end

endmodule

`timescale 1ps/1fs

module DG_DLUS_6X2 #( parameter circuit="sync" ) (U,L,LI,D,S,CP,QP,QN,VDD,VSS);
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

module DG_DX_4X2 #( parameter circuit="sync" ) (D,INIT,D0,CLK,QP,QN,VDD,VSS);
  input D,INIT,D0,CLK,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CLK, D, INIT, D0 *> QP, QN) = (`DX_C2Q*`DLY_MLTPLY);
  endspecify

  initial
    begin
      QP = D0;
      QN = ~D0;
    end

  always @(negedge CLK  or posedge INIT)
    begin
      if ($time < `INIT_TIME)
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

module DG_DUX_5X2 #( parameter circuit="sync" ) (U,D,INIT,D0,CLK,QP,QN,VDD,VSS);
  input U,D,INIT,D0,CLK,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CLK, U, D, INIT, D0 *> QP, QN) = (`DLUR_C2Q*`DLY_MLTPLY);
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

module DG_DLUX_7X2 #( parameter circuit="sync" ) (U,L,LI,D,INIT,D0,CLK,QP,QN,VDD,VSS);
  input U,L,LI,D,INIT,D0,CLK,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CLK, U, L, LI, D, INIT, D0 *> QP, QN) = (`DLUR_C2Q*`DLY_MLTPLY);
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

module DG_TDUR_6X2 #( parameter circuit="sync" ) (U,L,D,T,R,CLK,QP,QN,VDD,VSS);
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

module DG_DUR_4X2 #( parameter circuit="sync" ) (U,D,R,CLK,QP,QN,VDD,VSS);
  input U,D,R,CLK,VDD,VSS;
  output QP,QN;

  reg QP,QN;

  specify
    (CLK, U, D, R *> QP, QN) = (`JKDUR_C2Q*`DLY_MLTPLY);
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
            QP <= U ? D : QP;
            QN <= U ? ~D : QN;
          end
    end

endmodule // DG_DUR_4X2

`timescale 1ps/1fs

module DG_DR_DIFF #( parameter circuit="sync" ) (DP, DN, R, CP, CN, QP, QN, VDD, VSS);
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

module DG_DRC_DIFF #( parameter circuit="sync" ) (DP, DN, RP, RN, CP, CN, QP, QN, VDD, VSS);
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

module DG_D_DIFF #( parameter circuit="sync" ) (DP, DN, CP, CN, QP, QN, VDD, VSS);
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

module DG_MX_4X1 #( parameter circuit="async" ) (S3,S2,S1,S0,D3,D2,D1,D0,OUT,VDD,VSS);
  input S3,S2,S1,S0,D3,D2,D1,D0,VDD,VSS;
  output OUT;

  assign #(`MX_4X1 * `DLY_MLTPLY)
         OUT = (S0 == 1) ? D0 : 1'BZ,
         OUT = (S1 == 1) ? D1 : 1'BZ,
         OUT = (S2 == 1) ? D2 : 1'BZ,
         OUT = (S3 == 1) ? D3 : 1'BZ;
endmodule

`timescale 1ps/1fs

module DG_EMX_4X1 #( parameter circuit="async" ) (ENBL,S3,S2,S1,S0,D3,D2,D1,D0,OUT,VDD,VSS);
  input ENBL,S3,S2,S1,S0,D3,D2,D1,D0,VDD,VSS;
  output OUT;

  assign #(`EMX_4X1 * `DLY_MLTPLY)
         OUT = (ENBL == 1) ? ((S0 == 1) ? D0 : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S1 == 1) ? D1 : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S2 == 1) ? D2 : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S3 == 1) ? D3 : 1'BZ) : 1'B0;
endmodule

`timescale 1ps/1fs

module KM_EMX_4X1 #( parameter circuit="async" ) (ENBL,S3,S2,S1,S0,D3,D2,D1,D0,OUT,VDD,VSS);
  input ENBL,S3,S2,S1,S0,D3,D2,D1,D0,VDD,VSS;
  output OUT;

  assign #(`EMX_4X1 * `DLY_MLTPLY)
         OUT = (ENBL == 1) ? ((S0 == 1) ? D0 : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S1 == 1) ? D1 : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S2 == 1) ? D2 : 1'BZ) : 1'B0,
         OUT = (ENBL == 1) ? ((S3 == 1) ? D3 : 1'BZ) : 1'B0;
endmodule

`timescale 1ps/1fs

module DG_TDUX_7X2 #( parameter circuit="sync" ) (U,L,D,T,Q0,INIT,CLK,QP,QN,VDD,VSS);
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

module DG_JKDUX_8X2 #( parameter circuit="sync" ) (U,L,D,J,K,Q0,INIT,CLK,QP,QN,VDD,VSS);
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

module DG_NAB_C2 #( parameter circuit="async" ) (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`NAB_C2 * `DLY_MLTPLY) OUT = ~(A & B | C);

endmodule

`timescale 1ps/1fs

module DG_NAB_AC #( parameter circuit="async" ) (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`NAB_AC * `DLY_MLTPLY) OUT = ~(A & (B | C));

endmodule

`timescale 1ps/1fs

module DG_NABC_ABD #( parameter circuit="async" ) (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NABC_ABD * `DLY_MLTPLY) OUT = ~(A & B & (C | D));

endmodule

`timescale 1ps/1fs

module DG_NA_BC_BD #( parameter circuit="async" ) (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NA_BC_BD * `DLY_MLTPLY) OUT = ~(A | (B & (C | D)));

endmodule

`timescale 1ps/1fs

module DG_NAC_AD_BC_BD #( parameter circuit="async" ) (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NAC_AD_BC_BD * `DLY_MLTPLY) OUT = ~((A | B) & (C | D));

endmodule

`timescale 1ps/1fs

module DG_NA_BCD #( parameter circuit="async" ) (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NA_BCD * `DLY_MLTPLY) OUT = ~(A | (B & C & D));

endmodule

`timescale 1ps/1fs

module DG_NAB_CDA_CDB #( parameter circuit="async" ) (A,B,C,D,OUT,VDD,VSS);
  input A,B,C,D,VDD,VSS;
  output OUT;

  assign #(`NAB_CDA_CDB * `DLY_MLTPLY) OUT = ~((A & B) | ((A | B) & C & D));

endmodule

`timescale 1ps/1fs

module DG_NAB_AC_BC #( parameter circuit="async" ) (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`NAB_AC_BC * `DLY_MLTPLY) OUT = ~(A & (B | C) | (B & C));

endmodule

`timescale 1ps/1fs

module DG_NA_BC #( parameter circuit="async" ) (A,B,C,OUT,VDD,VSS);
  input A,B,C,VDD,VSS;
  output OUT;

  assign #(`NA_BC * `DLY_MLTPLY) OUT = ~(A | (B & C));

endmodule

`timescale 1ps/1fs

module DG_PRGT4 #( parameter circuit="async" ) (A3,A2,A1,A0,B3,B2,B1,B0,P,VDD,VSS);
  input A3,A2,A1,A0,B3,B2,B1,B0,VDD,VSS;
  output P;

  assign #(`PRGT4 * `DLY_MLTPLY) P = (A0 | B0) & (A1 | B1) & (A2 | B2) & (A3 | B3);

endmodule

`timescale 1ps/1fs

module DG_PRPA #( parameter circuit="async" ) (A3,A2,A1,A0,B0,P,VDD,VSS);
  input A3,A2,A1,A0,B0,VDD,VSS;
  output P;

  assign #(`PRPA * `DLY_MLTPLY) P = (A0 | B0) & A1 & A2 & A3;

endmodule

`timescale 1ps/1fs

module DG_PRPB #( parameter circuit="async" ) (A3,A2,A1,A0,P,VDD,VSS);
  input A3,A2,A1,A0,VDD,VSS;
  output P;

  assign #(`PRPB * `DLY_MLTPLY) P = A0 & A1 & A2 & A3;

endmodule

module DG_PRPF #( parameter circuit="async" ) (A3,A2,A1,A0,B7,P,VDD,VSS);
  input A3,A2,A1,A0,B7,VDD,VSS;
  output P;

  assign #(`PRPA * `DLY_MLTPLY) P = (A3 | B7) & A0 & A1 & A2;

endmodule

`timescale 1ps/1fs

module DG_TILO #( parameter circuit="async" ) (OUT,VDD,VSS);
  input VDD,VSS;
  output OUT;

  assign OUT = 0;

endmodule

`timescale 1ps/1fs

module DG_TIHI #( parameter circuit="async" ) (OUT,VDD,VSS);
  input VDD,VSS;
  output OUT;

  assign OUT = 1;

endmodule

`timescale 1ps/1fs

module DG_DMMY #( parameter circuit="async" ) (VDD,VSS);
  input VDD,VSS;
endmodule

`timescale 1ps/1fs
module CAP  #(parameter circuit = "async", parameter value = 1f) (P, N);
  input P, N;
endmodule
