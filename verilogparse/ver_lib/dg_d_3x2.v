`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_d_3x2 (d, cp, cn, qop, qon, vdd, vss);
	input d,cp,cn;
	output qop,qon;
	input vdd,vss;

	reg qp,qn;

	assign qop = qp;
	assign qon = qn;

	specify
		(negedge cp *> (qop +: d)) = (`D_C2Q*`DLY_MLTPLY);
		(posedge cn *> (qon -: d)) = (`D_C2Q*`DLY_MLTPLY);
	endspecify

	initial
		begin
		qp = 0;
		qn = 1;
		end

	always @(negedge cp)
		begin
		if ($time < `INIT_TIME)
			begin
			qp = 0;
			qn = 1;
			end
		else
			begin
			qp <= d;
			qn <= ~d;
			end
		end

endmodule
