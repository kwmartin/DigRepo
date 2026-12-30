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
    parameter circuit = "sync",     // passed by the netlist, not used
    parameter FILENAME = ""         // "": the file is named after the instance (%m.dat)
)(
  input [20:0] BS,
  output reg signed [20:0] DATA,
  input wire CLK, VDD, VSS
 );

  integer pout_file;

  
  integer dat_file, nmb_read, cnt;
  real Delay, Period, Hlf_Per, Qrtr_Per;

  initial
    begin                           // unnamed: a block name would become part of %m

    DATA = 21'hF0F0F;
    pout_file = 0;
    if (!pout_file)
      begin
      if (FILENAME == "") pout_file = $fopen($sformatf("%m.dat"), "w");
      else pout_file = $fopen(FILENAME, "w");
      end
    if (pout_file == `NULL)
      begin
      $display ("File could not be opened");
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
