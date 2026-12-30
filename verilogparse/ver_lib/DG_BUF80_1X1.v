`include "TECH_DIG.inc"

// DG_BUF80_1X1: buffer INV16_1X1 driving four INV20_1X1 in parallel (diglib28/sch/BUF80_1X1.sch).
// Delay: BUF20's, estimated, not characterized: both have an output stage 5 times the first (80/16 = 20/4),
// so the delay is the same when the load is in proportion (4 times BUF20's).
`timescale 1ps/1fs
module DG_BUF80_1X1 #( parameter circuit = "async") (IN,OUT,VDD,VSS);
  input IN,VDD,VSS;
  output OUT;

  buf #(`BUF20 * `DLY_MLTPLY) bfr1 (OUT,IN);

endmodule
