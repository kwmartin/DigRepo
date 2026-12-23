`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_dvd2_diff (cp,cn,qop,qon,vdd,vss);
input cp,cn,vdd,vss;
output qop,qon;
reg qp,qn;

assign qop = qp;
assign qon = qn;

	specify 
		(negedge cp *> (qop : cp)) = (`DVD2_C2Q*`DLY_MLTPLY);
		(posedge cn *> (qon : cn)) = (`DVD2_C2Q*`DLY_MLTPLY);
	endspecify

	initial
		begin
		qp = 0;
		qn = 1;
		end

   always @(negedge cp or posedge cn)
	   begin
	   qp <= ~qp;
	   qn <= qp;
	   end

endmodule
