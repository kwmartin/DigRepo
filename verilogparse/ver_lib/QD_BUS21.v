// QD_BUS21: records two signed 21-bit buses, RL (real) and QD (quadrature), in one file.
// On each falling edge of CLK: DATA <= QD, and one line "RL QD" (signed decimal) is written.
// From ~/IC_Design/Verilog/qd_bus21.v, with three changes:
//   - bus ports, as km_lib/sym/QD_BUS21.sym has them (the original has one port per bit);
//   - the falling edge of CLK, as OUT_BUS21 and the library's flip-flops (the original used the rising edge);
//   - a line holds the values sampled at its own edge (the original wrote those of the edge before).
// As in the original, nothing is written before OFF_TIME (ps).

`timescale 1ps / 10fs

module QD_BUS21 #(
    parameter FILENAME = "qdOut.dat",
    parameter OFF_TIME = 8000
)(
  input wire signed [20:0] RL,
  input wire signed [20:0] QD,
  output reg signed [20:0] DATA,
  input wire CLK, VDD, VSS
 );

  integer pout_file;

  initial
    begin
    DATA = 21'h0F0F;
    pout_file = $fopen(FILENAME, "w");
    if (pout_file == 0)
      $display("QD_BUS21: %s could not be opened", FILENAME);
    end

  always @(negedge CLK)
    begin
    DATA <= QD;
    if (pout_file != 0 && $time >= OFF_TIME)
      begin
      $fdisplay(pout_file, "%0d %0d", RL, QD);
      $fflush(pout_file);
      end
    end
endmodule
