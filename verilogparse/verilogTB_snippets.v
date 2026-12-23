
initial begin
  $dumpfile("dumpfile.vcd");
  $dumpvars(0, greycnt);
  A=0;
end

always begin
  #100000;
  $display("%08b %08b", A, B);
  A=A + 1;
  if(A==0) $finish;
end

integer n = 0;

initial begin
  $dumpfile("dumpfile.vcd");
  $dumpvars;
  A=0;
  B=0;
  #1000;
  A=1;
  #1000;
  B=1;
  #1000;
  A=0;
  #1000;
  B=0;
  #1000;
  B=1;
  #1000;
  B=0;
  A=0;
  #1000;
  B=1;
  #1000;
  A=1;
  #20000;
  A=0;
end

always begin
  if(n ==0 ) CK = 0;
  if(n == 23) $finish;
  n = n + 1;
  #5000;
  CK = !CK;
end

initial begin
#2000;
M ='h00; // we do not use mask bits

// reads
WEN=1;
CEN=0;
OEN=0;

ADD=0;
#10000;
ADD=1;
#10000;
ADD=2;
#10000;
ADD=3;
#10000;

// writes
WEN=0;
CEN=0;
OEN=1;

ADD=0;
DIN='h33;
#10000;
ADD=1;
DIN='h44;
#10000;
ADD=2;
DIN='h55;
#10000;
ADD=3;
DIN='h66;
#10000;

// reads
WEN=1;
OEN=0;

ADD=0;
#10000;
ADD=1;
#10000;
ADD=2;
#10000;
ADD=3;
#10000;
end
