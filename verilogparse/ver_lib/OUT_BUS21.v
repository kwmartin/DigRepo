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

`timescale 1ps / 10fs

module OUT_BUS21 #(
    parameter FILENAME = "OUT_BUS20.dat"
)(
  input [20:0] BS,
  output reg signed [20:0] DATA,
  input wire CLK, VDD, VSS
 );

  integer pout_file;

  
  integer dat_file, nmb_read, cnt;
  real Delay, Period, Hlf_Per, Qrtr_Per;

  initial
    begin : file_block

    DATA = 21'hF0F0F;
    pout_file = 0;
    if (!pout_file)
      begin
      pout_file = $fopen(FILENAME, "w");
      end
    if (pout_file == `NULL)
      begin
      $display ("File could not be opened");
      disable file_block;
      end
    end

  always @(negedge CLK)
    begin
        DATA <= BS;
        $display("BUS21: %d", BS);
        $fdisplay(pout_file, "%d", DATA);
        // $display("BUS21: %d", BS);
        $fflush(pout_file);
    end
endmodule
