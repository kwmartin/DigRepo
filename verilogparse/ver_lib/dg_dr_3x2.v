`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_dr_3x2 (d, r, cp, qp, qn, vdd, vss);
	input d,r,cp;
	output qp,qn;
	input vdd,vss;

	reg state;

	specify
		(negedge cp *> (qp +: d)) = (`DR_C2Q*`DLY_MLTPLY);
		(r *> qp) = (`DR_C2Q*`DLY_MLTPLY);
		(r *> qn) = (`DR_C2Q*`DLY_MLTPLY);
	endspecify

	initial
		begin
		state = 0;
		end

   always @(r)
		begin
		if (r)
			begin
	  		assign state = 0;
			end
		else
			begin
			deassign state;
			end
		end

	always @(negedge cp)
		begin
		if ($time < `INIT_TIME)
			begin
			state = 0;
			end
		else
			if (r)
				begin
				state <= 0;
				end
			else
				begin
				state <= d;
				end
		end

	assign qp = state;
	assign qn = ~state;

endmodule
