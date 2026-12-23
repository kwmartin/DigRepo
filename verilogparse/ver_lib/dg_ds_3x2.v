`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_ds_3x2 (d, s, cp, qp, qn, vdd, vss);
	input d,s,cp;
	output qp,qn;
	input vdd,vss;

	reg state;

	specify
		(negedge cp *> (qp +: d)) = (`DS_C2Q*`DLY_MLTPLY);
		(s *> qp) = (`DS_C2Q*`DLY_MLTPLY);
		(s *> qn) = (`DS_C2Q*`DLY_MLTPLY);
	endspecify

	initial
		begin
		state = 1;
		end

   always @(s)
		begin
		if (s)
			begin
	  		assign state = 1;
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
			state = 1;
			end
		else
			if (s)
				begin
				state <= 1;
				end
			else
				begin
				state <= d;
				end
		end

	assign qp = state;
	assign qn = ~state;

endmodule
