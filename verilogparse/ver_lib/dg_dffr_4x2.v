`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_dffr_4x2 (d, r, cp, cn, qop, qon, vdd, vss);
	input d,r,cp,cn;
	output qop,qon;
	input vdd,vss;

	reg qp,qn;

	assign qop = qp;
	assign qon = qn;

	specify
		(negedge cp *> (qop +: d)) = (`DFFR_C2Q*`DLY_MLTPLY);
		(posedge cn *> (qon -: d)) = (`DFFR_C2Q*`DLY_MLTPLY);
		(r *> qop) = (`DFFR_C2Q*`DLY_MLTPLY);
		(r *> qon) = (`DFFR_C2Q*`DLY_MLTPLY);
	endspecify

	initial
		begin
		qp = 0;
		qn = 1;
		end

   always @(r)
		begin
		if (r)
			begin
	  		assign qp = 0;
	  		assign qn = 1;
			end
		else
			begin
			deassign qp;
			deassign qn;
			end
		end

	always @(negedge cp)
		begin
		if ($time < `INIT_TIME)
			begin
			qp = 0;
			qn = 1;
			end
		else
			if (r)
				begin
				qp <= 0;
				qn <= 1;
				end
			else
				begin
				qp <= d;
				qn <= ~d;
				end
		end

endmodule
