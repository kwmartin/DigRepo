`include "TECH_DIG.inc"

`timescale 1ps/10fs
module dg_ds_4x2 (d, s, cp, cn, qop, qon, vdd, vss);
	input d,s,cp,cn;
	output qop,qon;
	input vdd,vss;

	reg qp,qn;

	assign qop = qp;
	assign qon = qn;

	specify
		(negedge cp *> (qop +: d)) = (`DS_C2Q*`DLY_MLTPLY);
		(posedge cn *> (qon -: d)) = (`DS_C2Q*`DLY_MLTPLY);
		(s *> qop) = (`DS_C2Q*`DLY_MLTPLY);
		(s *> qon) = (`DS_C2Q*`DLY_MLTPLY);
	endspecify

	initial
		begin
		qp = 1;
		qn = 0;
		end

   always @(s)
		begin
		if (s)
			begin
	  		assign qp = 1;
	  		assign qn = 0;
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
			qp = 1;
			qn = 0;
			end
		else
			if (s)
				begin
				qp <= 1;
				qn <= 0;
				end
			else
				begin
				qp <= d;
				qn <= ~d;
				end
		end

endmodule
