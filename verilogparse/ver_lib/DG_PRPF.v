`include "TECH_DIG.inc"

module DG_PRPF #( parameter circuit = "async") (
  input wire [3:0] A,
  input wire B7,
  output wire P,
  input wire VDD,VSS
);

  assign #(`PRPA * `DLY_MLTPLY) P = (A[3] | B7) & A[0] & A[1] & A[2];

endmodule
