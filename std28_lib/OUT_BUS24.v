`define DEBUG0 1 // after reading first line of data file
`define DEBUG1 1 // after reading each line of data file
`define DEBUG2 1 // after a posedge of SER_CLK

`define NULL 0
`define INIT_TM 1000

`timescale 1ps / 10fs

module cntrl;
initial
    $timeformat(-14, 5, "ps", 4);
endmodule

module OUT_BUS24 #(
    parameter FILENAME = "OUT_BUS24.dat",
    parameter circuit = "async",
    parameter term = "false"
)(
  input [23:0] BS,
  output reg [23:0] DATA,
  input wire CLK, VDD, VSS
 );

  integer pout_file;

  
  integer dat_file, nmb_read, cnt;
  real Delay, Period, Hlf_Per, Qrtr_Per;

  initial
    begin : file_block

    DATA = 24'hF0F0F;
    pout_file = $fopen(FILENAME, "w");
    if (pout_file == `NULL)
      begin
      $display ("File could not be opened");
      disable file_block;
      end
    end

  always @(negedge CLK)
    begin
        DATA <= BS;
        if (term == "true")
          $display("BUS24: 0x%06h", BS);
        if (pout_file != `NULL)
          begin
          $fdisplay(pout_file, "%06x", BS);
          $fflush(pout_file);
          end
    end
endmodule
