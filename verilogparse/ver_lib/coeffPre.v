// mltply_4bits.v using a mulitplexor approach to mimic hardware

`define DLY_MLTPLY 1.0 // Change for different technologies
`define DLY1 30.0
`define INIT_TIME 50

`timescale 1ps/1fs

module coeffPre
  ( 
  input [15:0] K,
  input Init,
  input Clk,
  output reg [15:0] Out1_,
  output reg [15:0] Out2_,
  output reg [15:0] Out3_,
  output reg [15:0] Out4_,
  output reg [15:0] Out5_,
  output reg [15:0] Out6_,
  output reg [15:0] Out7_,
  output reg [15:0] Out8_,
  output reg [15:0] Out9_,
  output reg [15:0] Out10_,
  output reg [15:0] Out11_,
  output reg [15:0] Out12_,
  output reg [15:0] Out13_,
  output reg [15:0] Out14_,
  output reg [15:0] Out15_,
  output reg Load,
  input VDD,
  input VSS
  );

  reg [3:0] state;
  reg [15:0] sum;
  reg signed [15:0] delt_k;
  wire signed [15:0] upd_val;

  assign delt_k = (K>>4);
  assign upd_val = sum - delt_k;

  initial
  begin
    state = 4'b0;
    Out1_ = 0;
    Out2_ = 0;
    Out3_ = 0;
    Out4_ = 0;
    Out5_ = 0;
    Out6_ = 0;
    Out7_ = 0;
    Out8_ = 0;
    Out9_ = 0;
    Out10_ = 0;
    Out11_ = 0;
    Out12_ = 0;
    Out13_ = 0;
    Out14_ = 0;
    Out15_ = 0;
  end

  always @(posedge Clk  or posedge Init)
  begin
    if ($time < `INIT_TIME)
      begin
        state <= 4'b0;
        sum <= upd_val ;
      end
    else if (Init)
      begin
        state <= 4'b0;
        sum <= upd_val ;
      end
    else
      begin
        state <= state - 1;
      end
  end

  always @ ( posedge Clk ) begin
    begin
      case (state)
      4'b0000 :
       begin
          sum <= K;
          Load <= 1;
        end
      4'b0001 : 
        begin
          Out1_<= upd_val;
          sum <= upd_val;
        end
      4'b0010 :
        begin
          Out2_<= upd_val;
          sum <= upd_val;
        end
      4'b0011 :
        begin
          Out3_<= upd_val;
          sum <= upd_val;
        end
      4'b0100 :
        begin
          Out4_<= upd_val;
          sum <= upd_val;
        end
      4'b0101 :
        begin
          Out5_<= upd_val;
          sum <= upd_val;
        end
      4'b0110 :
        begin
          Out6_<= upd_val;
          sum <= upd_val;
        end
      4'b0111 :
        begin
          Out7_<= upd_val;
          sum <= upd_val;
        end
      4'b1000 :
        begin
          Out8_<= upd_val;
          sum <= upd_val;
        end
      4'b1001 :
        begin
          Out9_<= upd_val;
          sum <= upd_val;
        end
      4'b1010 :
        begin
          Out10_<= upd_val;
          sum <= upd_val;
        end
      4'b1011 :
        begin
          Out11_<= upd_val;
          sum <= upd_val;
        end
      4'b1100 :
        begin
          Out12_<= upd_val;
          sum <= upd_val;
        end
      4'b1101 :
        begin
          Out13_<= upd_val;
          sum <= upd_val;
        end
      4'b1110 :
        begin
          Out14_<= upd_val;
          sum <= upd_val;
        end
      4'b1111 :
        begin
          Out15_<= upd_val;
          sum <= upd_val;
          Load <= 0;
        end
      endcase
    end
  end

endmodule  // coeffPre
