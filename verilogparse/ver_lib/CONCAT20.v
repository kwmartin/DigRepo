`define DEBUG0 0

`define NULL 0
`define INIT_TM 1000

`timescale 1ps / 1fs

module CONCAT20 #(parameter circuit = "sync")
  (
    input [19:0] IN,
    input CLK
  );

  reg [19:0] BS;

  initial begin
    BS = 0;
  end

  always @(negedge CLK) begin
    BS <= IN;
    if (`DEBUG0) begin
        $display ("Time: %t, at negedge CLK: BS: %05x", $realtime, BS);
    end
  end

endmodule
