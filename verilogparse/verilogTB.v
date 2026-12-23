reg VDD;
reg VSS;

initial begin
  $dumpfile("dumpfile.vcd");
  $dumpvars(0, tstDFF);
  VDD=1;
  VSS=0;
  d=0;
  #10000;
  d=1;
  #10000;
  d=0;
  #10000;
  $finish;
end

integer n = 0;

always begin
  if(n ==0 ) clk = 0;
  if(n >= 32) $finish;
  n = n + 1;
  #5000;
  clk = !clk;
end

always begin
  #2500;
  $display("%01b %01b %01b %01b %01b %01b %01b", clk, d, a0, a1, a2, a3, qp, qn);
end
