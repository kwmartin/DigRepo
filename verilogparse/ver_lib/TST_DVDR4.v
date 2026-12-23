`include "TECH_DIG.inc"

module TST_DVDR4
(

);
  wire [3:0] OUT ;
  reg VDD ;
  reg VSS ;
  reg CLK ;
  reg INIT ;


  integer n=0;
  always begin
    if(n ==0)
      begin
        CLK = 0;
        #0;
      end
    if(n >= 128*2)
      begin
        $display("*-* All Finished *-*");
        $display("AT FINISH: time is %0t", $time);
        $finish;
      end
    n = n + 1;
    #500.0;
    CLK = !CLK;
  end

  integer dsplyFile;
  initial begin
    dsplyFile = $fopen("DVDR4.out", "w");
  end

  always begin
    #1000;
    $fdisplay(dsplyFile, " %d", $signed(OUT));
  end

  initial begin
    $dumpfile("DVDR4_tb.vcd");
    $dumpvars(0, TST_DVDR4);
  end

  initial begin
    #(0)
    VDD=1;
    VSS=0;
    INIT=1;
    #(1000)
    INIT=0;
    #127000
    $finish;
  end


  DVDR4  Dvdr0 (  OUT[3:0]   ,  INIT  ,  CLK  ,   VDD, VSS    );
endmodule
