`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_dr_4x1 (d, r, cp, cn, qop, vdd, vss);
	input d,r,cp,cn;
	output qop;
	input vdd,vss;

	reg qp;

	assign qop = qp;

	specify
		(negedge cp *> (qop +: d)) = (`DR_C2Q*`DLY_MLTPLY);
		(r *> qop) = (`DR_C2Q*`DLY_MLTPLY);
	endspecify

	initial
		begin
		qp = 0;
		end

   always @(r)
		begin
		if (r)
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
			if (r)
				begin
				qp <= 0;
				end
			else
				begin
				qp <= d;
				end
		end

endmodule
