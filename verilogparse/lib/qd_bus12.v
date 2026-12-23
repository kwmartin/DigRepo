`define DEBUG0 1 // after reading first line of data file
`define DEBUG1 1 // after reading each line of data file
`define DEBUG2 1 // after a posedge of SER_CLK

`define NULL 0
`define INIT_TM 1000
`define OFF_TIME 8000 // Inhibit Saving outputs into file before OFF_TIME

`timescale 1ps / 1fs
module cntrl;
initial
    $timeformat(-14, 5, "ps", 4);
endmodule

`timescale 1ps / 1fs

module QD_BUS12 (
  input RL11, RL10, RL9, RL8, RL7, RL6, RL5, RL4, RL3, RL2, RL1, RL0,
  input QD11, QD10, QD9, QD8, QD7, QD6, QD5, QD4, QD3, QD2, QD1, QD0,
  output wire DATA11, DATA10, DATA9, DATA8, DATA7, DATA6, DATA5, DATA4, DATA3, DATA2, DATA1, DATA0,
  input wire CLK, VDD, VSS
 );

  integer pout_file;

  reg [11:0] DAT_BS;
  
  wire [11:0] RL_BS;
  wire [11:0] QD_BS;

  reg signed [11:0] reg2;
  reg signed [11:0] reg3;

  reg [15:0] nmb_lns;
  
  integer dat_file, nmb_read, cnt;
  real Delay, Period, Hlf_Per, Qrtr_Per;

  assign  RL_BS = {
      RL11, RL10, RL9, RL8, RL7, RL6, RL5, RL4, RL3, RL2, RL1, RL0
      };

  assign  QD_BS = {
      QD11, QD10, QD9, QD8, QD7, QD6, QD5, QD4, QD3, QD2, QD1, QD0
      };

 assign {
      DATA11, DATA10, DATA9, DATA8, DATA7, DATA6, DATA5, DATA4, DATA3, DATA2, DATA1, DATA0
      } = DAT_BS;

  initial
    begin : file_block

    DAT_BS = 12'hF0F;
    pout_file = 0;
    if (!pout_file)
      begin
      pout_file = $fopen("qdOut.dat", "w");
      end
    if (pout_file == `NULL)
      begin
      $display ("PrllOut.dat File could not be opened");
      disable file_block;
      end
    reg2 = 16'hbeef;

/*
    if (`DEBUG0)
      begin
      $display ("Time: %tns at L60 (DEBUG0)",
            $realtime/100000);
      end
*/

    // $display("BS1 = %b", RL_BS);

    // $fclose(pout_file);
    end

  always @(posedge CLK)
    begin
        reg2 <= RL_BS;
        reg3 <= QD_BS;
        DAT_BS <= RL_BS;
/*
        if (reg2 >= 2048)
          begin
            reg2 = reg2 - 4096;
          end
        DAT_BS <= RL_BS;
        $display("%t %b%b%b%b%b%b%b%b%b%b%b%b BS: %5d", $realtime/100000, RL11, RL10, RL9, RL8, RL7, RL6, RL5, RL4, RL3, RL2, RL1, RL0, RL_BS);
        $display("%0h", reg2);
*/
/*
        $fdisplay(pout_file, "%t BS: %b%b%b%b%b%b%b%b%b%b%b%b RL_BS: %5d", $realtime/100000, RL11, RL10, RL9, RL8, RL7, RL6, RL5, RL4, RL3, RL2, RL1, RL0, DAT_BS);
        $fdisplay(pout_file, "%t DATA: %b%b%b%b%b%b%b%b%b%b%b%b RL_BS: %5d", $realtime/100000, DATA11, DATA10, DATA9, DATA8, DATA7, DATA6, DATA5, DATA4, DATA3, DATA2, DATA1, DATA0, DAT_BS);
        $fdisplay(pout_file, "%t reg2: %5d", $realtime/100000, reg2);
*/
      if ($time >= `OFF_TIME)
        begin
        $fdisplay(pout_file, "%5d %5d", reg2, reg3);
        $fflush(pout_file);
      end
        // $display ("Time: %tns at L78, RL_BS changged, %b", $realtime/100000, RL_BS);
        // $display ("Time: %tns at L79, RL_BS changged, 0x%4h", $realtime/100000, RL_BS);
        // $display("reg2[15]: %0b", reg2[15]);
        // $display("Decimal: %0d", reg2);
        // $display("Decimal: %d", reg2);
        // $display("Decimal: %3d", reg2);
        // $display("Binary: %0b", reg2);
        // $display("Binary: %b", reg2);
        // $display("Binary: %3b", reg2);
        // $display("Hex: %0h", reg2);
        // $display("Hex: %h", reg2);
        // $display("Hex: %3h", reg2);
        // $display("%b%b%b%b%b%b%b%b%b%b%b%b%b%b%b%b",RL15, RL14, RL13, RL12, RL11, RL10, RL9, RL8, RL7, RL6, RL5, RL4, RL3, RL2, RL1, RL0);
    end
endmodule
