`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_dvd2_2x1 (cp,cn,qp,vdd,vss);
input cp,cn,vdd,vss;
output qp;
reg qp;

	specify 
		(negedge cp *> (qp : cp)) = (`DVD2_C2Q*`DLY_MLTPLY);
	endspecify

	initial
		begin
		qp = 0;
		end

   always @(negedge cp or posedge cn)
	   begin
	   qp <= ~qp;
	   end

endmodule
