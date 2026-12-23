`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_drc_diff (dp, dn, rp, rn, cp, cn, qop, qon, vdd, vss);
	input dp,dn,rp, rn,cp,cn;
	output qop,qon;
	input vdd,vss;

	reg qp;
	assign qop = qp;
	assign qon = ~qp;

	specify
		(cp, cn, dp, dn, rp, rn *> qop, qon) = (`DRDIFF_C2Q*`DLY_MLTPLY);
		(negedge cp *> (qop +: dp)) = (`DRDIFF_C2Q*`DLY_MLTPLY);
		(posedge cn *> (qon -: dp)) = (`DRDIFF_C2Q*`DLY_MLTPLY);
		(negedge cp *> (qop +: dn)) = (`DRDIFF_C2Q*`DLY_MLTPLY);
		(posedge cn *> (qon -: dn)) = (`DRDIFF_C2Q*`DLY_MLTPLY);
		(rp *> qop) = (`DRDIFF_C2Q*`DLY_MLTPLY);
		(rp *> qon) = (`DRDIFF_C2Q*`DLY_MLTPLY);
	endspecify

	initial
		begin
		qp = 0;
		end

   always @(rp)
		begin
		if (rp)
			begin
	  		assign qp = 0;
			end
		else
			begin
			deassign qp;
			end
		end

	always @(negedge cp)
		begin
		if ($time < `INIT_TIME)
			begin
			qp = 0;
			end
		else
			qp <= dp;
		end

endmodule
