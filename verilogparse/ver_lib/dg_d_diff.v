`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_d_diff (dp, dn, cp, cn, qop, qon, vdd, vss);
	input dp,dn,cp,cn;
	output qop,qon;
	input vdd,vss;

	reg qp;
	reg qn;

	assign qop = qp;
	assign qon = ~qp;

	specify
		(cp, cn, dp, dn *> qop, qon) = (`DDIFF_C2Q*`DLY_MLTPLY);
		(negedge cp *> (qop +: dp)) = (`DDIFF_C2Q*`DLY_MLTPLY);
		(posedge cn *> (qon -: dp)) = (`DDIFF_C2Q*`DLY_MLTPLY);
		(negedge cp *> (qop +: dn)) = (`DDIFF_C2Q*`DLY_MLTPLY);
		(posedge cn *> (qon -: dn)) = (`DDIFF_C2Q*`DLY_MLTPLY);
	endspecify

	initial
		begin
		qp = 0;
		qn = 1;
		end

	always @(negedge cp or posedge cn)
		begin
		if ($time < `INIT_TIME)
			begin
			qp = 0;
			qn = 1;
			end
		else
			begin
			qp <= dp;
			qn <= ~dp;
			end
		end

endmodule
