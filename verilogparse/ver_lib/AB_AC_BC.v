`include "TECH_DIG.inc"

`timescale 1ps/1fs
module AB_AC_BC #( parameter circuit = "async" ) (A,B,C,OUT,VDD,VSS);
input A,B,C,VDD,VSS;
output OUT;

   assign #(`AB_AC_BC * `DLY_MLTPLY) OUT = (A&(B | C) | B&C);

endmodule
